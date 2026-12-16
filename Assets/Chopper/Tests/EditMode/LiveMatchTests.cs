using Chopper.Presentation.Menu;
using Chopper.Presentation.Profile;
using Chopper.Services.Sessions;
using NUnit.Framework;

namespace Chopper.Tests
{
    public sealed class LiveMatchTests
    {
        // As LiveMatches.cs (Cloud Code) writes it.
        private const string Json = "[{\"id\":\"m-1\",\"map\":\"Map_SatansCauldron\",\"mode\":\"ctn\",\"scoreA\":12,\"scoreB\":9,\"secondsLeft\":301,\"players\":2,\"at\":1797390000}]";

        [Test]
        public void List_ReadsTheModulesJson()
        {
            var match = UnityLiveMatchService.Parse(Json)[0];
            Assert.AreEqual(("m-1", "Map_SatansCauldron", "ctn", 12, 9, 301, 2),
                (match.id, match.map, match.mode, match.scoreA, match.scoreB, match.secondsLeft, match.players));
            Assert.AreEqual("ALPHA 12 - 9 BRAVO  •  6 MIN LEFT", LiveMatchesModel.DetailOf(match));
            Assert.AreEqual("2 PILOTS", LiveMatchesModel.PlayersOf(match));
        }

        [TestCase("")]
        [TestCase(null)]
        [TestCase("[]")]
        public void List_Empty(string json) => Assert.AreEqual(0, UnityLiveMatchService.Parse(json).Count);

        [Test]
        public void FreeForAll_ShowsNoTeamScore() =>
            Assert.AreEqual("1 MIN LEFT", LiveMatchesModel.DetailOf(new LiveMatchListing { mode = "ffa", secondsLeft = 0 }));

        [TestCase("1.2.3.4", "31000", "1.2.3.4:31000")]
        [TestCase("", "31000", "")]
        [TestCase("1.2.3.4", null, "")]
        [TestCase("1.2.3.4", "0", "")]
        public void ServerAddress_NeedsBothParts(string ip, string port, string expected) =>
            Assert.AreEqual(expected, ServerLiveReportSystem.AddressOf(ip, port));
    }
}
