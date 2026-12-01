using System.Collections.Generic;
using Chopper.Simulation.Config;
using UnityEngine;

namespace Chopper.Presentation.Hangar
{
    /// <summary>
    /// The hangar's look and camera (plan section 5, "Customisation UI"). Materials are made by Setup step 7 from the
    /// style guide palette: faint Console Green lines over the painted chopper, Cruise Pink for the selected slot,
    /// Lightning Yellow for an empty socket.
    /// </summary>
    [CreateAssetMenu(menuName = "Chopper/Hangar/Hangar Settings", fileName = "HangarSettings")]
    public sealed class HangarSettings : ScriptableObject, IValidatedAsset
    {
        [Header("Online")]
        [SerializeField, Tooltip("Unity Matchmaker queue that FIND MATCH joins (its pool allocates Edgegap servers).")]
        private string matchQueue = "Default";

        [Header("Wireframe")]
        [SerializeField, Tooltip("Line meshes of every chassis and module model (baked by Setup step 7).")]
        private WireframeLibrary wireframes;
        [SerializeField, Tooltip("Wireframe over the painted chopper: keep it dim (under the bloom threshold) so it stays " +
                                 "subtle. Empty = no overlay.")]
        private Material overlay;
        [SerializeField, Tooltip("Lines of the module in the selected slot.")] private Material highlight;
        [SerializeField, Tooltip("Marker on an empty socket; it pulses.")] private Material emptySocket;
        [SerializeField, Tooltip("Lines of a part as the scan builds it (bright, over the bloom threshold).")]
        private Material scan;
        [SerializeField, Tooltip("Faces that meet at a bigger angle get a line (used when baking).")]
        private float creaseDegrees = 35f;
        [SerializeField, Tooltip("Metres the lines sit off the surface (used when baking).")]
        private float linePush = 0.01f;

        [Header("Camera")]
        [SerializeField, Tooltip("Overview: camera distance from the chopper's centre, in chopper lengths.")]
        private float overviewDistance = 1.0f;
        [SerializeField, Tooltip("Overview: camera height above the centre, in chopper lengths.")]
        private float overviewHeight = 0.2f;
        [SerializeField] private float overviewFieldOfView = 40f;
        [SerializeField, Tooltip("Overview: the chopper size (metres, rotor disc included) the distance is measured for.")]
        private float overviewReferenceSize = 15.5f;
        [SerializeField, Range(0f, 1f), Tooltip("Overview: 0 = the camera stays at one distance for every chassis (a large " +
                                                "chopper looks large), 1 = the camera moves back to fit each chopper the same.")]
        private float overviewSizeFollow = 0.55f;
        [SerializeField, Tooltip("Turntable speed in the overview (degrees per second).")]
        private float idleSpin = 12f;
        [SerializeField, Tooltip("The idle spin stops while the mouse is this close to the chopper on screen (part of the " +
                                 "screen; it covers the callout cards).")]
        private float spinHoldMargin = 0.12f;
        [SerializeField, Tooltip("Seconds for the idle spin to stop or start again (about 95 %).")]
        private float spinEaseSeconds = 0.35f;
        [SerializeField, Tooltip("Where the chopper (overview) or the module (slot) shows on screen (viewport, y up): the " +
                                 "middle of the gap between the hangar panels.")]
        private Vector2 viewCentre = new(0.47f, 0.47f);
        [SerializeField, Tooltip("Overview: where the chopper shows (viewport, y up): the middle of the space between the " +
                                 "left edge, the header, the stats column and the slot tiles.")]
        private Vector2 overviewViewCentre = new(0.39f, 0.5f);
        [SerializeField, Tooltip("Chassis bay: where the chopper shows (viewport, y up): right of the offer list and the " +
                                 "detail panel. The chopper turns at the showcase spin and the player cannot turn it.")]
        private Vector2 showcaseViewCentre = new(0.77f, 0.47f);
        [SerializeField, Tooltip("Chassis bay: turntable speed (degrees per second).")]
        private float showcaseSpin = 18f;
        [SerializeField, Tooltip("Chassis bay: camera distance against the overview (above 1 = further back), so the chopper " +
                                 "fits the right-hand space side-on.")]
        private float showcaseDistance = 1.45f;
        [SerializeField, Tooltip("Slot focus: part of the view height the module fills. The camera looks at the module " +
                                 "from the side it sits on.")]
        private float focusFill = 0.45f;
        [SerializeField, Tooltip("Slot focus: a module counts as at least this big (metres, radius), so small parts keep " +
                                 "some chopper round them.")]
        private float focusMinRadius = 0.9f;
        [SerializeField, Tooltip("Slot focus: ... or this part of the chopper's length if that is bigger (big chassis).")]
        private float focusMinRadiusFraction = 0.08f;
        [SerializeField, Tooltip("Slot focus: nearest camera distance (metres).")]
        private float focusMinDistance = 3f;
        [SerializeField, Tooltip("Slot focus: farthest camera distance, in chopper lengths.")]
        private float focusDistance = 1.1f;
        [SerializeField, Tooltip("Slot focus: degrees the camera looks down at a socket in the top half of the chopper.")]
        private float focusElevation = 25f;
        [SerializeField, Tooltip("Slot focus: degrees for a socket in the bottom half (below 0 = from below, so wings do " +
                                 "not hide pylons).")]
        private float focusElevationBelow = -12f;
        [SerializeField, Tooltip("Rotor slot: part of the view width the rotor disc spans. The camera keeps the overview " +
                                 "angle and only moves back until the disc fits.")]
        private float rotorFill = 0.55f;
        [SerializeField, Tooltip("Slot focus: field of view.")] private float focusFieldOfView = 35f;
        [SerializeField, Tooltip("Use each socket's own focus pose (SocketAuthoring: offset, field of view, yaw) instead of " +
                                 "the automatic one. For hand-tuned chassis.")]
        private bool useSocketPoses;
        [SerializeField, Tooltip("Seconds to blend the camera and turntable to a slot (about 95 % there).")]
        private float focusBlendSeconds = 0.4f;
        [SerializeField, Tooltip("Empty socket marker: size in metres and pulses per second.")]
        private float socketMarkerSize = 0.5f;
        [SerializeField] private float socketPulseRate = 1.5f;

        [Header("Turning")]
        [SerializeField, Tooltip("Mouse drag on the empty view: degrees the chopper turns per pixel.")]
        private float dragDegreesPerPixel = 0.35f;
        [SerializeField, Tooltip("After a drag the chopper keeps turning and slows down at this rate (per second).")]
        private float flingDamping = 4f;
        [SerializeField, Tooltip("Gamepad right stick: degrees per second at full tilt.")]
        private float stickTurnSpeed = 140f;
        [SerializeField, Tooltip("Seconds after a drag before the idle spin starts again.")]
        private float spinResumeDelay = 3f;
        [SerializeField, Tooltip("Slot focus: the most a drag turns away from the socket's view (degrees, each way). It " +
                                 "springs back when another slot opens.")]
        private float focusTurnLimit = 60f;

        [Header("Animation")]
        [SerializeField, Tooltip("Seconds for the scan line to build a chassis (or a module) from bottom to top.")]
        private float scanSeconds = 0.7f;
        [SerializeField, Tooltip("Seconds a part's lines glow in the highlight colour after the scan reaches it.")]
        private float scanGlowSeconds = 0.35f;
        [SerializeField, Tooltip("A fitted module slides in from this far out (metres) ...")]
        private float fitSlideDistance = 0.8f;
        [SerializeField, Tooltip("... in this many seconds.")]
        private float fitSlideSeconds = 0.3f;

        [SerializeField, Tooltip("Rotors hold still while they build and while their slot is open; this many seconds to stop or reach full speed.")]
        private float rotorSpinUpSeconds = 1.2f;

        [Header("Look")]
        [SerializeField, Tooltip("Bloom and vignette for the neon lines.")] private UnityEngine.Rendering.VolumeProfile volume;

        public WireframeLibrary Wireframes => wireframes;
        public Material Overlay => overlay;
        public Material Highlight => highlight;
        public Material EmptySocket => emptySocket;
        public Material Scan => scan;
        public float CreaseDegrees => creaseDegrees;
        public float LinePush => linePush;
        public float OverviewDistance => overviewDistance;
        public float OverviewReferenceSize => overviewReferenceSize;
        public float OverviewSizeFollow => overviewSizeFollow;
        public float OverviewHeight => overviewHeight;
        public float OverviewFieldOfView => overviewFieldOfView;
        public string MatchQueue => matchQueue;
        public float IdleSpin => idleSpin;
        public float SpinHoldMargin => spinHoldMargin;
        public float SpinEaseSeconds => spinEaseSeconds;
        public float FocusDistance => focusDistance;
        public float FocusElevation => focusElevation;
        public float FocusElevationBelow => focusElevationBelow;
        public float RotorFill => rotorFill;
        public Vector2 ViewCentre => viewCentre;
        public Vector2 OverviewViewCentre => overviewViewCentre;
        public Vector2 ShowcaseViewCentre => showcaseViewCentre;
        public float ShowcaseSpin => showcaseSpin;
        public float ShowcaseDistance => showcaseDistance;
        public float FocusFill => focusFill;
        public float FocusMinRadius => focusMinRadius;
        public float FocusMinRadiusFraction => focusMinRadiusFraction;
        public float FocusMinDistance => focusMinDistance;
        public float FocusFieldOfView => focusFieldOfView;
        public bool UseSocketPoses => useSocketPoses;
        public float FocusBlendSeconds => focusBlendSeconds;
        public float SocketMarkerSize => socketMarkerSize;
        public float SocketPulseRate => socketPulseRate;
        public UnityEngine.Rendering.VolumeProfile Volume => volume;
        public float DragDegreesPerPixel => dragDegreesPerPixel;
        public float FlingDamping => flingDamping;
        public float StickTurnSpeed => stickTurnSpeed;
        public float SpinResumeDelay => spinResumeDelay;
        public float FocusTurnLimit => focusTurnLimit;
        public float ScanSeconds => scanSeconds;
        public float ScanGlowSeconds => scanGlowSeconds;
        public float FitSlideDistance => fitSlideDistance;
        public float FitSlideSeconds => fitSlideSeconds;
        public float RotorSpinUpSeconds => rotorSpinUpSeconds;

        public void CollectProblems(List<string> problems)
        {
            if (wireframes == null) problems.Add($"{name}: no wireframe library. Press '7. Build hangar'.");
            else wireframes.CollectProblems(problems);
            if (overlay == null || highlight == null || emptySocket == null || scan == null)
                problems.Add($"{name}: a hangar material is missing. Press '7. Build hangar'.");
            if (focusBlendSeconds <= 0f) problems.Add($"{name}: focus blend time must be above 0.");
            if (spinEaseSeconds <= 0f) problems.Add($"{name}: spin ease time must be above 0.");
            if (flingDamping <= 0f) problems.Add($"{name}: fling damping must be above 0.");
            if (focusFill <= 0f) problems.Add($"{name}: focus fill must be above 0.");
            if (rotorFill <= 0f) problems.Add($"{name}: rotor fill must be above 0.");
        }

        /// <summary>Editor only: used by the setup tool.</summary>
        public void InitialiseScan(Material scanMaterial) => scan = scanMaterial;

        /// <summary>Editor only: used by the setup tool.</summary>
        public void Initialise(WireframeLibrary library, Material overlayMaterial, Material highlightMaterial,
            Material socketMaterial, UnityEngine.Rendering.VolumeProfile profile)
        {
            wireframes = library;
            overlay = overlayMaterial;
            highlight = highlightMaterial;
            emptySocket = socketMaterial;
            volume = profile;
        }
    }
}
