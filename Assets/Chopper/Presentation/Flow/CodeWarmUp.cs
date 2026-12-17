using System;
using System.Collections.Generic;
using System.Reflection;
using System.Reflection.Emit;
using System.Runtime.CompilerServices;
using System.Threading;
using System.Threading.Tasks;
using Unity.Entities;

namespace Chopper.Presentation.Flow
{
    /// <summary>
    /// Compiles the code of every system ahead of its first use, on a background thread. The game runs on Mono, which compiles a
    /// method when it is first called: in an online lobby you have no chopper, so the HUD, camera, sound and effect systems
    /// first ran together in the frame your chopper came, as the match opened (75-146 ms, 17 Dec 2026). It follows the calls
    /// in each method: most of the cost is in the generic engine code that a system uses with our components.
    /// </summary>
    public static class CodeWarmUp
    {
        private const string AssemblyPrefix = "Chopper.";
        private const BindingFlags All = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;

        /// <returns>How many methods were compiled.</returns>
        public static Task<int> Start(CancellationToken cancel) => Task.Run(() => new Walk(cancel).Run(), cancel);

        /// <summary>The game's own systems. Public for tests.</summary>
        public static List<Type> SystemTypes()
        {
            var found = new List<Type>();
            foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
            {
                if (!IsOurs(assembly)) continue;
                foreach (var type in assembly.GetTypes())
                    if (!type.IsAbstract && !type.ContainsGenericParameters &&
                        (typeof(ComponentSystemBase).IsAssignableFrom(type) || type.IsValueType && typeof(ISystem).IsAssignableFrom(type)))
                        found.Add(type);
            }
            return found;
        }

        private static bool IsOurs(Assembly assembly)
        {
            var name = assembly.GetName().Name;
            return name.StartsWith(AssemblyPrefix, StringComparison.Ordinal) && !name.Contains("Editor") && !name.Contains("Tests");
        }

        /// <summary>The methods that a method calls. Public for tests.</summary>
        public static List<MethodBase> Calls(MethodBase method)
        {
            var calls = new List<MethodBase>();
            var code = method.GetMethodBody()?.GetILAsByteArray();
            if (code == null) return calls;
            var typeArguments = method.DeclaringType != null && method.DeclaringType.IsGenericType ? method.DeclaringType.GetGenericArguments() : null;
            var methodArguments = method.IsGenericMethod ? method.GetGenericArguments() : null;
            for (var at = 0; at < code.Length;)
            {
                var value = code[at++];
                var operation = value == 0xFE ? Codes.Two[code[at++]] : Codes.One[value];
                switch (operation.OperandType)
                {
                    case OperandType.InlineNone:
                        break;
                    case OperandType.ShortInlineBrTarget:
                    case OperandType.ShortInlineI:
                    case OperandType.ShortInlineVar:
                        at += 1;
                        break;
                    case OperandType.InlineVar:
                        at += 2;
                        break;
                    case OperandType.InlineI8:
                    case OperandType.InlineR:
                        at += 8;
                        break;
                    case OperandType.InlineSwitch:
                        at += 4 + 4 * BitConverter.ToInt32(code, at);
                        break;
                    case OperandType.InlineMethod:
                        try
                        {
                            calls.Add(method.Module.ResolveMethod(BitConverter.ToInt32(code, at), typeArguments, methodArguments));
                        }
                        catch (Exception)
                        {
                            // Some calls cannot be resolved alone.
                        }
                        at += 4;
                        break;
                    default:
                        at += 4;
                        break;
                }
            }
            return calls;
        }

        /// <summary>Every operation of the byte code, by its value.</summary>
        private static class Codes
        {
            public static readonly OpCode[] One = new OpCode[256], Two = new OpCode[256];

            static Codes()
            {
                foreach (var field in typeof(OpCodes).GetFields(BindingFlags.Public | BindingFlags.Static))
                {
                    var code = (OpCode)field.GetValue(null);
                    (code.Size == 2 ? Two : One)[code.Value & 0xFF] = code;
                }
            }
        }

        private sealed class Walk
        {
            private readonly CancellationToken _cancel;
            private readonly HashSet<IntPtr> _seen = new();
            private readonly Stack<MethodBase> _open = new();

            public Walk(CancellationToken cancel) => _cancel = cancel;

            public int Run()
            {
                foreach (var type in SystemTypes()) Add(type);
                var count = 0;
                while (_open.Count > 0)
                {
                    _cancel.ThrowIfCancellationRequested();
                    var method = _open.Pop();
                    if (!Compile(method)) continue;
                    count++;
                    foreach (var call in Calls(method))
                        if (IsWanted(call)) Add(call);
                }
                return count;
            }

            /// <summary>Our own code, and generic code made for the types in the call. The rest is in use already.</summary>
            private static bool IsWanted(MethodBase call) =>
                call.IsGenericMethod || call.DeclaringType != null && (call.DeclaringType.IsGenericType || IsOurs(call.DeclaringType.Assembly));

            /// <summary>One type and the types inside it (the queries that the Entities source generator writes).</summary>
            private void Add(Type type)
            {
                foreach (var method in type.GetMethods(All)) Add(method);
                foreach (var constructor in type.GetConstructors(All)) Add(constructor);
                foreach (var nested in type.GetNestedTypes(All))
                    if (!nested.ContainsGenericParameters) Add(nested);
            }

            private void Add(MethodBase method)
            {
                if (method.IsAbstract || method.ContainsGenericParameters || method.DeclaringType != null && method.DeclaringType.ContainsGenericParameters) return;
                if (_seen.Add(method.MethodHandle.Value)) _open.Push(method);
            }

            private static bool Compile(MethodBase method)
            {
                try
                {
                    if (method.GetMethodBody() == null) return false;
                    RuntimeHelpers.PrepareMethod(method.MethodHandle);
                    method.MethodHandle.GetFunctionPointer();
                    return true;
                }
                catch (Exception)
                {
                    // Not every method can be compiled alone; it compiles at its first call, as before.
                    return false;
                }
            }
        }
    }
}
