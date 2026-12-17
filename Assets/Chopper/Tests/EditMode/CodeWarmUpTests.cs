using System.Linq;
using Chopper.Presentation.Camera;
using Chopper.Presentation.Flow;
using NUnit.Framework;

namespace Chopper.Tests
{
    public sealed class CodeWarmUpTests
    {
        private static T Same<T>(T value) => value;
        private static int CallsTwo(int value) => value switch
        {
            0 => Same(1),
            1 => Same(2),
            2 => UnityEngine.Mathf.Max(value, 3),
            _ => 4,
        };

        [Test]
        public void SystemTypes_HasTheGamesSystems() => Assert.That(CodeWarmUp.SystemTypes(), Does.Contain(typeof(ObserverCameraSystem)));

        [Test]
        public void Calls_FindsGenericAndPlainCalls()
        {
            var method = typeof(CodeWarmUpTests).GetMethod(nameof(CallsTwo), System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static);
            var calls = CodeWarmUp.Calls(method);
            Assert.That(calls.Count(c => c.Name == nameof(Same) && c.IsGenericMethod && !c.ContainsGenericParameters), Is.EqualTo(2));
            Assert.That(calls.Any(c => c.Name == "Max"), Is.True);
        }
    }
}
