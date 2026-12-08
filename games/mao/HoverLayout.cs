using UnityEngine;

namespace Nostalgames.ZhCN
{
    public static class HoverLayout
    {
        public static void FitPopup(Component window)
        {
            if (PlayerPrefs.GetInt("language") != 0) return;

            var camera = Camera.main;
            var frame = window.GetComponent<Renderer>();
            var text = window.transform.Find("Text");
            var label = text ? text.GetComponent<TextMesh>() : null;
            if (!camera || !camera.orthographic || !frame || !label || string.IsNullOrEmpty(label.text)) return;

            label.text = label.text.Replace("\nStatus: ", "\n状态：")
                .Replace(">COMECON</color>", ">经互会</color>")
                .Replace(">ASEAN</color>", ">东盟</color>")
                .Replace("<color=green>", "<color=#83D69A>")
                .Replace("<color=red>", "<color=#FF8B83>")
                .Replace("<color=#852D33>", "<color=#FF8B83>");
            var ink = label.color;
            if (ink.r >= .95f && ink.g >= .95f && ink.b >= .95f)
                label.color = new Color(.949f, .918f, .859f, ink.a);
            if (label.font && label.font.dynamic && label.fontSize > 0) {
                // Render the glyphs more finely while keeping their size in the scene.
                int currentSize = label.fontSize;
                int renderSize = currentSize * 3 / 2;
                label.fontSize = renderSize;
                label.characterSize *= (float)currentSize / renderSize;
            }
            bool multiline = label.text.IndexOf('\n') >= 0;
            if (multiline) {
                label.alignment = TextAlignment.Left;
                label.lineSpacing *= 1.14f;
                if (label.fontStyle == FontStyle.Bold) label.fontStyle = FontStyle.Normal;
            }

            var glyphs = text.GetComponent<Renderer>();
            if (!glyphs) return;
            Bounds box = frame.bounds;
            Bounds body = glyphs.bounds;
            if (box.size.x <= 0f || box.size.y <= 0f || body.size.x <= 0f || body.size.y <= 0f) return;

            float viewHeight = camera.orthographicSize * 2f;
            float viewWidth = viewHeight * camera.aspect;
            float padding = viewHeight * 0.014f;
            float width = Mathf.Max(box.size.x, body.size.x + 2f * padding);
            float height = Mathf.Max(box.size.y, body.size.y + 2f * padding);
            float fit = Mathf.Min(1f, (viewWidth - 2f * padding) / width, (viewHeight - 2f * padding) / height);

            float scaleX = width / box.size.x;
            float scaleY = height / box.size.y;
            var frameScale = window.transform.localScale;
            var bodyScale = text.localScale;
            window.transform.localScale = new Vector3(frameScale.x * scaleX * fit, frameScale.y * scaleY * fit, frameScale.z);
            text.localScale = new Vector3(bodyScale.x / scaleX, bodyScale.y / scaleY, bodyScale.z);

            box = frame.bounds;
            body = glyphs.bounds;
            float dx = multiline ? box.min.x + padding * fit - body.min.x : box.center.x - body.center.x;
            text.position += new Vector3(dx, box.center.y - body.center.y, 0f);

            var center = camera.transform.position;
            float edgeX = (viewWidth - box.size.x) * 0.5f - padding;
            float edgeY = (viewHeight - box.size.y) * 0.5f - padding;
            float x = Mathf.Clamp(box.center.x, center.x - edgeX, center.x + edgeX);
            float y = Mathf.Clamp(box.center.y, center.y - edgeY, center.y + edgeY);
            window.transform.position += new Vector3(x - box.center.x, y - box.center.y, 0f);
        }
    }
}
