using System;
using System.Collections.Generic;
using Chopper.Presentation.Hangar;
using Chopper.Simulation.Loadout;
using Chopper.Simulation.Match;

namespace Chopper.Presentation.Lobby
{
    /// <summary>
    /// The loadout picker in the lobby (owner, 5 Dec: players can change their loadout while they wait): steps through
    /// the chassis and pilots the player has unlocked. A chassis uses the player's saved build for it (hangar), else its
    /// stock modules. Each change is saved (the hangar shows it next time) and waits in <see cref="TakeOutgoing"/> for
    /// <see cref="LobbyChatSendSystem"/> to send it. The server checks the unlocks again and stops taking changes
    /// <see cref="LobbyRules.LoadoutLockSeconds"/> before the start.
    /// </summary>
    public sealed class LobbyLoadout
    {
        private readonly LoadoutCatalog _catalog;
        private readonly LoadoutChoiceStore _store;
        private readonly Func<IPlayerUnlocks> _unlocks;
        private readonly List<ChassisDefinition> _chassis = new();
        private readonly List<PilotDefinition> _pilots = new();
        private int _chassisIndex;
        private int _pilotIndex;
        private ushort _skinId;
        private bool _pending;

        public LobbyLoadout(LoadoutCatalog catalog, LoadoutChoiceStore store, Func<IPlayerUnlocks> unlocks)
        {
            _catalog = catalog;
            _store = store;
            _unlocks = unlocks;
        }

        /// <summary>There is something to pick (a catalog with a chassis).</summary>
        public bool Available => _chassis.Count > 0;
        public string ChassisName => _chassis.Count > 0 ? _chassis[_chassisIndex].DisplayName : "";
        /// <summary>"" = no pilot.</summary>
        public string PilotName => _pilots.Count > 0 && _pilots[_pilotIndex] != null ? _pilots[_pilotIndex].CallSign : "NO PILOT";

        public event Action Changed;

        /// <summary>Reads the unlocked lists and the saved choice. Call when the lobby opens.</summary>
        public void Refresh()
        {
            _chassis.Clear();
            _pilots.Clear();
            if (_catalog == null) return;
            var unlocks = _unlocks?.Invoke();
            var level = unlocks?.Level ?? int.MaxValue;
            foreach (var chassis in _catalog.Chassis)
                if (chassis != null && _catalog.TryGetChassis(chassis.Id, out var spec) && spec.UnlockLevel <= level)
                    _chassis.Add(chassis);
            _pilots.Add(null);
            foreach (var pilot in _catalog.Pilots)
                if (pilot != null && pilot.UnlockLevel <= level) _pilots.Add(pilot);

            _store.TryLoad(out var saved, out _skinId);
            _chassisIndex = Math.Max(0, _chassis.FindIndex(c => c.Id == saved.ChassisId));
            var pilotId = _store.Pilot;
            _pilotIndex = Math.Max(0, _pilots.FindIndex(p => p != null ? p.Id == pilotId : pilotId == 0));
            _pending = false;
            Changed?.Invoke();
        }

        public void StepChassis(int step)
        {
            if (_chassis.Count < 2) return;
            _chassisIndex = Wrap(_chassisIndex + step, _chassis.Count);
            Apply();
        }

        public void StepPilot(int step)
        {
            if (_pilots.Count < 2) return;
            _pilotIndex = Wrap(_pilotIndex + step, _pilots.Count);
            Apply();
        }

        /// <summary>The changed loadout to send, or false.</summary>
        public bool TakeOutgoing(out LobbyLoadoutRpc rpc)
        {
            rpc = default;
            if (!_pending || _chassis.Count == 0) return false;
            _pending = false;
            rpc = LobbyLoadoutRpc.From(LoadoutCode.From(Selection(_chassis[_chassisIndex]), PilotId), _skinId);
            return true;
        }

        private ushort PilotId => _pilots.Count > 0 && _pilots[_pilotIndex] != null ? _pilots[_pilotIndex].Id : (ushort)0;

        private void Apply()
        {
            var chassis = _chassis[_chassisIndex];
            _store.Save(Selection(chassis), _skinId, chassis.Class);
            _store.Pilot = PilotId;
            _pending = true;
            Changed?.Invoke();
        }

        /// <summary>The saved build of the chassis, else its stock modules.</summary>
        private LoadoutSelection Selection(ChassisDefinition chassis)
        {
            if (_store.TryLoadBuild(chassis.Id, out var saved) && saved.ChassisId == chassis.Id) return saved;
            var modules = new ushort[chassis.Slots.Count];
            for (var i = 0; i < modules.Length; i++)
                modules[i] = i < chassis.DefaultModules.Count && chassis.DefaultModules[i] != null
                    ? chassis.DefaultModules[i].Id
                    : LoadoutSelection.EmptySlot;
            return new LoadoutSelection(chassis.Id, modules);
        }

        private static int Wrap(int value, int count) => ((value % count) + count) % count;
    }
}
