using System.Linq;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Hud;
using Chopper.Simulation.Input;
using NUnit.Framework;
using UnityEngine;

namespace Chopper.Tests
{
    /// <summary>The player's own keys: change, swap, save, load, reset. Keeps the keys saved on this PC.</summary>
    public sealed class KeyBindingTests
    {
        private const string Saved = "Chopper.Input.Bindings";
        private string _before;
        private PlayerControls _controls;
        private InputPrompts _prompts;
        private KeyBindings _keys;

        [SetUp]
        public void SetUp()
        {
            _before = PlayerPrefs.GetString(Saved, "");
            PlayerPrefs.DeleteKey(Saved);
            _controls = new PlayerControls();
            _prompts = new InputPrompts(_controls);
            _prompts.Use(PromptDevice.KeyboardMouse);
            _keys = new KeyBindings(_controls, _prompts);
        }

        [TearDown]
        public void TearDown()
        {
            _keys.Dispose();
            Object.DestroyImmediate(_controls.asset);
            if (_before.Length > 0) PlayerPrefs.SetString(Saved, _before);
            else PlayerPrefs.DeleteKey(Saved);
        }

        private KeyBindings.Slot Key(string label, int index = 0) => _keys.Rows.Single(r => r.Label == label).Keyboard[index];

        [Test]
        public void EveryControlHasAKeyboardKey_AndNoKeyDoesTwoThings()
        {
            Assert.That(_keys.Rows.All(r => r.Keyboard.Count > 0), Is.True);
            Assert.That(_keys.Rows.SelectMany(r => r.Keyboard).Select(_keys.KeyName).ToList(), Is.Unique);
            Assert.That(_keys.Rows.SelectMany(r => r.Pad).Select(_keys.KeyName).ToList(), Is.Unique);
        }

        [Test]
        public void AssignAFreeKey_ChangesTheKeyAndThePrompt()
        {
            var changes = 0;
            _prompts.Changed += () => changes++;
            Assert.That(_keys.Assign(Key("REPAIR (HOLD)"), "<Keyboard>/h"), Is.Null);
            Assert.That(_prompts.Fill("HOLD {Repair}"), Is.EqualTo("HOLD H"));
            Assert.That(_keys.IsCustom(Key("REPAIR (HOLD)")), Is.True);
            Assert.That(changes, Is.EqualTo(1));
            Assert.That(_keys.Version, Is.EqualTo(1));
        }

        [Test]
        public void AssignAKeyInUse_SwapsTheTwo()
        {
            Assert.That(_keys.Assign(Key("REPAIR (HOLD)"), "<Keyboard>/f"), Is.EqualTo("PILOT ABILITY"));
            Assert.That(_keys.KeyName(Key("REPAIR (HOLD)")), Is.EqualTo("F"));
            Assert.That(_keys.KeyName(Key("PILOT ABILITY")), Is.EqualTo("R"));
            // And back: both are on their defaults again.
            _keys.Assign(Key("REPAIR (HOLD)"), "<Keyboard>/r");
            Assert.That(_keys.IsCustom(Key("REPAIR (HOLD)")), Is.False);
            Assert.That(_keys.IsCustom(Key("PILOT ABILITY")), Is.False);
        }

        [Test]
        public void AssignLeftShift_TakesItFromBoost()
        {
            Assert.That(_keys.Assign(Key("DIVE"), "<Keyboard>/leftShift"), Is.EqualTo("BOOST"));
            Assert.That(_keys.KeyName(Key("BOOST")), Does.Contain("CTRL").Or.Contain("CONTROL"));
        }

        [Test]
        public void AxisKeys_ChangeOneSideOnly()
        {
            _keys.Assign(Key("THRUST UP"), "<Keyboard>/i");
            Assert.That(_keys.KeyName(Key("THRUST UP")), Is.EqualTo("I"));
            Assert.That(_keys.KeyName(Key("THRUST DOWN")), Is.EqualTo("S"));
        }

        [Test]
        public void SavedKeys_LoadIntoOtherControls_AndResetClearsThem()
        {
            _keys.Assign(Key("REPAIR (HOLD)"), "<Keyboard>/h");
            var flight = new PlayerControls();
            try
            {
                ControlOverrides.Load(flight);
                Assert.That(flight.Flight.Repair.bindings[0].effectivePath, Is.EqualTo("<Keyboard>/h"));
                _keys.ResetAll();
                ControlOverrides.Load(flight);
                Assert.That(flight.Flight.Repair.bindings[0].effectivePath, Is.EqualTo("<Keyboard>/r"));
                Assert.That(_keys.KeyName(Key("REPAIR (HOLD)")), Is.EqualTo("R"));
            }
            finally
            {
                Object.DestroyImmediate(flight.asset);
            }
        }
    }
}
