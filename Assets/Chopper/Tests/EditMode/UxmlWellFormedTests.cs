using System.IO;
using System.Xml;
using NUnit.Framework;

namespace Chopper.Tests
{
    /// <summary>
    /// Every UXML file under Assets/Chopper is well-formed XML. A bad file (for example "--" inside a comment) imports
    /// with no error and loads as an empty tree, so the whole HUD silently disappears (3 Dec).
    /// </summary>
    public class UxmlWellFormedTests
    {
        [Test]
        public void AllChopperUxml_ParseAsXml()
        {
            var files = Directory.GetFiles("Assets/Chopper", "*.uxml", SearchOption.AllDirectories);
            Assert.That(files, Is.Not.Empty);
            foreach (var file in files)
            {
                var document = new XmlDocument();
                Assert.DoesNotThrow(() => document.Load(file), file);
            }
        }
    }
}
