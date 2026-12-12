using UnityEngine;

namespace Nostalgames.ZhCN
{
    public static class HoverLayout
    {
        public static void FitPopup(Component window)
        {
            if (!window || PlayerPrefs.GetInt("language") != 0) return;

            var camera = Camera.main;
            var frame = window.GetComponent<Renderer>();
            var text = window.transform.Find("Text");
            var label = text ? text.GetComponent<TextMesh>() : null;
            if (!camera || !camera.orthographic || !frame || !label) return;
            string original = label.text;
            if (string.IsNullOrEmpty(original)) return;

            string content = original.Replace("\nStatus: ", "\n状态：")
                .Replace(">COMECON</color>", ">经互会</color>")
                .Replace(">ASEAN</color>", ">东盟</color>")
                .Replace("<color=green>", "<color=#83D69A>")
                .Replace("<color=red>", "<color=#FF8B83>")
                .Replace("<color=#852D33>", "<color=#FF8B83>");
            if (content != original) label.text = content;
            var ink = label.color;
            if (ink.r >= .95f && ink.g >= .95f && ink.b >= .95f)
                label.color = new Color(.949f, .918f, .859f, ink.a);
            // All 25 SizeScript_PopUp labels in build 21377206 start at 27.
            // Match only that source size, leaving already sampled or custom fonts alone.
            const int sourceSize = 27, renderSize = sourceSize * 3 / 2;
            if (label.fontSize == sourceSize && label.font && label.font.dynamic) {
                label.fontSize = renderSize;
                label.characterSize *= (float)sourceSize / renderSize;
            }
            bool multiline = content.IndexOf('\n') >= 0;
            if (multiline) {
                label.alignment = TextAlignment.Left;
                if (label.lineSpacing < 1.14f) label.lineSpacing = 1.14f;
                if (label.fontStyle == FontStyle.Bold) label.fontStyle = FontStyle.Normal;
            }

            var glyphs = text.GetComponent<Renderer>();
            if (!glyphs) return;
            Bounds box = frame.bounds;
            Bounds body = glyphs.bounds;
            if (box.size.x <= 0f || box.size.y <= 0f || body.size.x <= 0f || body.size.y <= 0f) return;

            float viewHeight = camera.orthographicSize * 2f;
            float viewWidth = viewHeight * camera.aspect;
            if (viewWidth <= 0f || viewHeight <= 0f) return;
            // Reserve margins before fitting the text. A very wide empty frame can
            // shrink independently, so a short caption stays at its readable size.
            float padding = Mathf.Min(viewWidth, viewHeight) * .014f;
            float fit = Mathf.Min(1f, Mathf.Min((viewWidth - 4f * padding) / body.size.x,
                                                (viewHeight - 4f * padding) / body.size.y));
            float width = Mathf.Clamp(box.size.x, body.size.x * fit + 2f * padding, viewWidth - 2f * padding);
            float height = Mathf.Clamp(box.size.y, body.size.y * fit + 2f * padding, viewHeight - 2f * padding);
            float scaleX = width / box.size.x;
            float scaleY = height / box.size.y;
            var frameScale = window.transform.localScale;
            var bodyScale = text.localScale;
            window.transform.localScale = new Vector3(frameScale.x * scaleX, frameScale.y * scaleY, frameScale.z);
            text.localScale = new Vector3(bodyScale.x * fit / scaleX, bodyScale.y * fit / scaleY, bodyScale.z);

            box = frame.bounds;
            body = glyphs.bounds;
            float dx = multiline ? box.min.x + padding - body.min.x : box.center.x - body.center.x;
            text.position += new Vector3(dx, box.center.y - body.center.y, 0f);

            var center = camera.transform.position;
            float edgeX = Mathf.Max(0f, (viewWidth - box.size.x) * 0.5f - padding);
            float edgeY = Mathf.Max(0f, (viewHeight - box.size.y) * 0.5f - padding);
            float x = Mathf.Clamp(box.center.x, center.x - edgeX, center.x + edgeX);
            float y = Mathf.Clamp(box.center.y, center.y - edgeY, center.y + edgeY);
            window.transform.position += new Vector3(x - box.center.x, y - box.center.y, 0f);
        }
    }
}
