using System;
using System.Collections.Generic;
using Chopper.Presentation.Bridge;
using Chopper.Presentation.Hangar;
using UnityEngine;
using UnityEngine.UIElements;

namespace Chopper.UI.Hangar
{
    /// <summary>
    /// The chassis bay of <c>Hangar.uxml</c> (owner, 1 Dec 2026: "a window like character select but styled like a
    /// shop"; it looks like a shop but is not called one). It opens from a class card's brand strip; class tabs switch
    /// to the other classes, and EQUIP keeps it open so several classes can be assigned in one visit. Offers on the left (one per maker of that class), the chopper on
    /// the pad in the middle as a wireframe hologram, and the shown offer on the right: maker logo, name, slogan,
    /// advertising copy, stock specs and EQUIP. Hover or focus previews an offer on the pad; EQUIP sets the class to it;
    /// Escape or gamepad B closes and goes back (<see cref="HangarModel.Back"/>). Made by <see cref="HangarView"/>.
    /// </summary>
    public sealed class ChassisShopView
    {
        private const string HiddenClass = "hangar--hidden";
        private const string ShownClass = "chassis-offer--shown";
        private const string LockedClass = "chassis-offer--locked";
        private const string FlashClass = "chassis-shop__name--flash";

        private readonly HangarModel _model;
        private readonly PresentationContext _context;
        private readonly Action<bool> _hologram;
        private readonly VisualElement _screen;
        private readonly Label _classLabel;
        private readonly VisualElement _tabs;
        private readonly VisualElement _offers;
        private readonly VisualElement _logo;
        private readonly Label _maker;
        private readonly Label _name;
        private readonly Label _tagline;
        private readonly Label _copy;
        private readonly VisualElement _specs;
        private readonly Label _state;
        private readonly Button _equip;
        private readonly List<Button> _tiles = new();
        /// <summary>The model's open state as last shown (the screen stays visible while its close plays).</summary>
        private bool _open;
        private int _shown = -1;

        /// <param name="hologram">Turns the pad's wireframe on (true) while the shop is open, and back (false).</param>
        public ChassisShopView(VisualElement root, HangarModel model, PresentationContext context, Action<bool> hologram)
        {
            _model = model;
            _context = context;
            _hologram = hologram;
            _screen = root.Q("chassis-shop");
            _classLabel = root.Q<Label>("shop-class");
            _tabs = root.Q("shop-tabs");
            _offers = root.Q("shop-offers");
            _logo = root.Q("shop-logo");
            _maker = root.Q<Label>("shop-maker");
            _name = root.Q<Label>("shop-name");
            _tagline = root.Q<Label>("shop-tagline");
            _copy = root.Q<Label>("shop-copy");
            _specs = root.Q("shop-specs");
            _state = root.Q<Label>("shop-state");
            _equip = root.Q<Button>("shop-equip");
            if (_screen == null) return;
            _equip.clicked += OnEquip;
        }

        public void Dispose()
        {
            if (_screen == null) return;
            _equip.clicked -= OnEquip;
            if (_open) _hologram?.Invoke(false);
        }

        /// <summary>Called from <see cref="HangarView"/> on every model change.</summary>
        public void Refresh()
        {
            if (_screen == null) return;
            var open = _model.ShopOpen;
            var wasOpen = _open;
            _open = open;
            if (open && !wasOpen)
            {
                WindowTransition.Open(_screen, HiddenClass);
                _hologram?.Invoke(true);
            }
            if (!open)
            {
                if (!wasOpen) return;
                WindowTransition.Close(_screen, HiddenClass, null);
                _hologram?.Invoke(false);
                _shown = -1;
                return;
            }

            var cards = _model.ClassCards;
            var classIndex = _model.ClassIndex;
            _classLabel.text = classIndex >= 0 && classIndex < cards.Count ? $"{cards[classIndex].Name} CLASS // {_model.Brands.Count} MAKERS" : "";
            BuildTabs();
            BuildOffers(focus: !wasOpen);
            ShowOffer();
        }

        private void OnEquip()
        {
            if (_model.EquipShown()) Play(_context.Sounds != null ? _context.Sounds.ChassisScan : null);
        }

        /// <summary>One tab per class (SCOUT, GUNSHIP...): the bay assigns the chassis of every class.</summary>
        private void BuildTabs()
        {
            if (_tabs == null) return;
            _tabs.Clear();
            var cards = _model.ClassCards;
            for (var i = 0; i < cards.Count; i++)
            {
                var index = i;
                var tab = new Button(() => _model.ShowShopClass(index)) { text = cards[i].Name };
                tab.AddToClassList("chassis-shop__tab");
                tab.AddToClassList("chopper-title");
                tab.EnableInClassList("chassis-shop__tab--active", i == _model.ClassIndex);
                _tabs.Add(tab);
            }
        }

        /// <summary>One tile per offer: mark, maker, name, and EQUIPPED / OWNED / LEVEL n on the right.</summary>
        private void BuildOffers(bool focus)
        {
            _offers.Clear();
            _tiles.Clear();
            var brands = _model.Brands;
            for (var i = 0; i < brands.Count; i++)
            {
                var index = i;
                var brand = brands[i];
                var tile = new Button(() =>
                {
                    // Click on the shown offer equips it; on another, shows it.
                    if (index == _model.BrandIndex) OnEquip();
                    else _model.ShowBrand(index);
                });
                tile.AddToClassList("chassis-offer");
                tile.EnableInClassList(ShownClass, i == _model.BrandIndex);
                tile.EnableInClassList(LockedClass, brand.Locked);
                tile.RegisterCallback<PointerEnterEvent>(_ => _model.ShowBrand(index));
                tile.RegisterCallback<FocusInEvent>(_ => _model.ShowBrand(index));

                var mark = new VisualElement { pickingMode = PickingMode.Ignore };
                mark.AddToClassList("chassis-offer__mark");
                if (brand.Mark != null) mark.style.backgroundImage = new StyleBackground(brand.Mark);
                tile.Add(mark);

                var text = new VisualElement { pickingMode = PickingMode.Ignore };
                text.AddToClassList("chassis-offer__text");
                text.Add(Text(brand.Maker, "chassis-offer__maker"));
                text.Add(Text(brand.Name, "chassis-offer__name", title: true));
                tile.Add(text);

                var tag = brand.Equipped ? "EQUIPPED" : brand.Locked ? $"LEVEL {brand.UnlockLevel}" : "OWNED";
                var tagLabel = Text(tag, "chassis-offer__tag");
                tagLabel.EnableInClassList("chassis-offer__tag--equipped", brand.Equipped);
                tile.Add(tagLabel);

                _offers.Add(tile);
                _tiles.Add(tile);
            }
            var shown = _model.BrandIndex;
            if (focus && shown >= 0 && shown < _tiles.Count) _tiles[shown].Focus();
        }

        /// <summary>The shown offer on the right; its name flashes in when the offer changes.</summary>
        private void ShowOffer()
        {
            var brands = _model.Brands;
            var index = _model.BrandIndex;
            if (index < 0 || index >= brands.Count) return;
            var brand = brands[index];
            var logo = brand.Logo != null ? brand.Logo : brand.Mark;
            _logo.style.backgroundImage = logo != null ? new StyleBackground(logo) : new StyleBackground();
            _logo.EnableInClassList("chassis-shop__logo--mark", brand.Logo == null);
            _maker.text = brand.Maker;
            _name.text = brand.Name;
            _tagline.text = string.IsNullOrEmpty(brand.Tagline) ? "" : $"“{brand.Tagline}”";
            _copy.text = brand.Copy;

            _specs.Clear();
            foreach (var spec in brand.Specs)
            {
                var row = new VisualElement { pickingMode = PickingMode.Ignore };
                row.AddToClassList("chassis-spec");
                row.Add(Text(spec.Label, "chassis-spec__label"));
                var track = new VisualElement { pickingMode = PickingMode.Ignore };
                track.AddToClassList("chassis-spec__track");
                var fill = new VisualElement { pickingMode = PickingMode.Ignore };
                fill.AddToClassList("chassis-spec__fill");
                fill.style.width = Length.Percent(spec.Fraction * 100f);
                track.Add(fill);
                row.Add(track);
                row.Add(Text(spec.Text, "chassis-spec__value"));
                _specs.Add(row);
            }

            _state.text = brand.Equipped ? "EQUIPPED ON THIS CLASS"
                : brand.Locked ? $"UNLOCKS AT LEVEL {brand.UnlockLevel}" : "IN YOUR HANGAR";
            _equip.text = brand.Equipped ? "[ KEEP ]" : "[ EQUIP ]";
            _equip.SetEnabled(!brand.Locked);

            if (index == _shown) return;
            if (_shown >= 0) Play(_context.Sounds != null ? _context.Sounds.UINavigate : null);
            _shown = index;
            _name.AddToClassList(FlashClass);
            _name.schedule.Execute(() => _name.RemoveFromClassList(FlashClass)).StartingIn(16);
        }

        private void Play(Presentation.Audio.SoundCue cue)
        {
            if (cue != null) _context.Audio.Play(cue);
        }

        private static Label Text(string text, string className, bool title = false)
        {
            var label = new Label(text) { pickingMode = PickingMode.Ignore };
            label.AddToClassList(className);
            if (title) label.AddToClassList("chopper-title");
            return label;
        }
    }
}
