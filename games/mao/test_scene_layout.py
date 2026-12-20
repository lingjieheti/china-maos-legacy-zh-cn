"""Scene geometry and the Chinese formatter used by the five Unity entry points."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


def run_formatter_test(harness):
    csc = Path(os.environ['WINDIR']) / 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    if not csc.is_file():
        csc = Path(os.environ['WINDIR']) / 'Microsoft.NET/Framework/v4.0.30319/csc.exe'
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        (work / 'Check.cs').write_text(harness, encoding='utf-8-sig')
        binary = work / 'Check.exe'
        subprocess.run([str(csc), '/nologo', '/utf8output', '/out:' + str(binary),
                        str(HERE / 'ChineseLayout.cs'), str(work / 'Check.cs')], check=True)
        subprocess.run([str(binary)], check=True)


class SceneLayout(unittest.TestCase):
    @unittest.skipUnless(os.name == 'nt', 'compile the shipped Chinese formatter')
    def test_cabinet_names_on_cards_rosters_and_age_labels(self):
        run_formatter_test(r'''using System;
using Nostalgames.ZhCN;
class Check {
    static void Eq(string input, int language, string expected) {
        if (ChineseLayout.FormatCabinetNames(input, language) != expected) throw new Exception(input);
    }
    static void Main() {
        Eq("毛 泽东", 0, "毛泽东");
        Eq("毛\r 泽东\r (83)", 0, "毛泽东（83岁）");
        Eq("江 青 (62)", 0, "江青（62岁）");
        Eq("华 国锋\r\n毛 泽东\n乔 冠华\n-", 0, "华国锋\r\n毛泽东\n乔冠华\n-");
        Eq("毛 泽东 (83)", 1, "毛 泽东 (83)");
        foreach (string name in new[] {null, "", "雅克 希拉克", "Vasili Kostylev", "Mao Zedong",
                                      "高 星 (22)", "江 青霞", "江  青", "领袖 毛 泽东"}) Eq(name, 0, name);
    }
}''')

    @unittest.skipUnless(os.getenv("MAO_LAYOUT_STAGE"), "requires patched game scenes")
    def test_event_and_results_headlines_clear_the_same_top_bar(self):
        import UnityPy
        stage = Path(os.environ["MAO_LAYOUT_STAGE"])
        positions = []
        for scene, heading_id in (("level11", 359), ("level16", 107)):
            objects = UnityPy.load((stage / scene).read_bytes()).file.objects
            title = objects[heading_id].read()
            owner = objects[title.m_GameObject.m_PathID].read()
            transform = objects[owner.m_Component[0].component.m_PathID].read()
            self.assertEqual(owner.m_Name, "NAME")
            positions.append((title.m_CharacterSize, transform.m_LocalPosition.y))
        for (left, right) in zip(*positions):
            self.assertAlmostEqual(left, right, places=5)

    @unittest.skipUnless(os.name == 'nt', 'the shipped formatter uses Windows .NET Framework')
    def test_diplomacy_map_viewport_follows_resize_and_scene_reentry(self):
        run_formatter_test(r'''
using System;
using Nostalgames.ZhCN;
class Check {
    static void Require(float actual, float want) {
        if (Math.Abs(actual - want) > 0.00001f) throw new Exception("diplomacy viewport");
    }
    static void Main() {
        var firstMap = new object();
        var secondMap = new object();
        Require(ChineseLayout.MapViewportHeight(firstMap, 1280, 720), 0);
        Require(ChineseLayout.MapViewportHeight(firstMap, 1024, 768), 0.75f);
        Require(ChineseLayout.MapViewportHeight(firstMap, 1024, 768), 0);
        Require(ChineseLayout.MapViewportHeight(firstMap, 1280, 800), 0.9f);
        Require(ChineseLayout.MapViewportHeight(secondMap, 1280, 800), 0.9f);
        Require(ChineseLayout.MapViewportHeight(secondMap, 0, 0), 0);
        Require(ChineseLayout.MapViewportHeight(secondMap, 1280, 720), 1);
        Require(ChineseLayout.MapViewportHeight(secondMap, 2560, 1080), 0);
    }
}
''')

    @unittest.skipUnless(os.name == 'nt', 'the shipped formatter uses Windows .NET Framework')
    def test_incomplete_save_feedback_follows_the_clicked_slot(self):
        run_formatter_test(r'''
using System;
using System.IO;
using Nostalgames.ZhCN;
class Check {
    static void Require(bool value) { if (!value) throw new Exception("load feedback regression"); }
    static void Main() {
        var menu = new object();
        string exists = Path.GetTempFileName(), absent = exists + ".absent";
        const string summary = "日期：1976-5-1";
        const string missingFile = summary + "\n无法读取：缺少存档文件。";
        const string missingIndex = summary + "\n无法读取：缺少本机存档索引。";
        try {
            Require(ChineseLayout.LoadIndexKey(1) == "data1411" && ChineseLayout.LoadIndexKey(4) == "data1414");
            Require(ChineseLayout.CanReadListedSave(menu, 1, exists, true));
            Require(!ChineseLayout.CanReadListedSave(menu, 1, absent, true));
            for (int i = 0; i < 3; i++)
                Require(ChineseLayout.LoadRowDetails(summary, menu, 1) == missingFile);
            Require(ChineseLayout.LoadRowDetails(summary, new object(), 1) == summary);
            Require(ChineseLayout.LoadRowDetails(summary, menu, 2) == summary);
            Require(ChineseLayout.LoadRowDetails(summary, menu, 1) == summary);
            Require(!ChineseLayout.CanReadListedSave(menu, 2, exists, false));
            Require(ChineseLayout.LoadRowDetails(summary, menu, 2) == missingIndex);
            Require(ChineseLayout.CanReadListedSave(menu, 2, exists, true));
            Require(ChineseLayout.LoadRowDetails(summary, menu, 2) == summary);
            Require(!ChineseLayout.CanReadListedSave(menu, 1, absent, false));
            Require(ChineseLayout.LoadRowDetails(summary, menu, 1) == missingFile);
            Require(!File.Exists(absent) && new FileInfo(exists).Length == 0);
        } finally {
            File.Delete(exists);
        }
    }
}''')

    @unittest.skipUnless(os.environ.get("MAO_LAYOUT_STAGE"), "requires patched game scenes")
    def test_fixed_hover_descriptions_leave_room_for_headings(self):
        import UnityPy
        stage = Path(os.environ["MAO_LAYOUT_STAGE"])
        for filename, bodies in {"level6": (1208, 1260), "level8": (654,), "level21": (386,)}.items():
            with self.subTest(scene=filename):
                objects = UnityPy.load((stage / filename).read_bytes()).file.objects
                for path_id in bodies:
                    body = objects[path_id].read()
                    self.assertEqual(body.m_Alignment, 0)
                    self.assertAlmostEqual(body.m_LineSpacing, 1.08)
                    self.assertEqual(body.m_FontSize, 45 if filename == "level8" else 30)
                if filename == "level8":
                    self.assertAlmostEqual(objects[431].read().m_LocalPosition.x, -7.65, places=4)
                    for path_id in (631, 636):
                        self.assertEqual(objects[path_id].read().m_Alignment, 1)
                    title = objects[631].read()
                    self.assertEqual((title.m_Font.m_FileID, title.m_Font.m_PathID), (3, 108))
                    material, = objects[531].read().m_Materials
                    self.assertEqual((material.m_FileID, material.m_PathID), (3, 2))

    @unittest.skipUnless(os.environ.get("MAO_LAYOUT_STAGE"), "requires patched game scenes")
    def test_personnel_hover_uses_the_chinese_font_and_its_material(self):
        import UnityPy
        scene = Path(os.environ["MAO_LAYOUT_STAGE"]) / "level14"
        objects = UnityPy.load(scene.read_bytes()).file.objects
        for pid in range(1641, 1659):
            text = objects[pid].read()
            self.assertEqual((text.m_Font.m_FileID, text.m_Font.m_PathID), (3, 48))
            owner = objects[text.m_GameObject.m_PathID].read()
            renderer, = (objects[c.component.m_PathID].read() for c in owner.m_Component
                         if objects[c.component.m_PathID].type.name == "MeshRenderer")
            material, = renderer.m_Materials
            self.assertEqual((material.m_FileID, material.m_PathID), (3, 3))

    @unittest.skipUnless(os.environ.get("MAO_LAYOUT_STAGE"), "requires patched game scenes")
    def test_both_playlists_accept_the_song_titles(self):
        import UnityPy
        scene = UnityPy.load((Path(os.environ["MAO_LAYOUT_STAGE"]) / "level5").read_bytes()).file.objects
        tracks = [obj.read() for obj in scene.values() if obj.type.name == "CircleCollider2D"]
        self.assertEqual(len(tracks), 40)
        for circle in tracks:
            song = scene[circle.m_GameObject.m_PathID].read()
            components = [scene[pair.component.m_PathID] for pair in song.m_Component]
            box, = [c.read() for c in components if c.type.name == "BoxCollider2D"]
            self.assertEqual(box.m_GameObject.m_PathID, circle.m_GameObject.m_PathID)
            self.assertAlmostEqual(circle.m_Radius, .215)
            self.assertLessEqual(box.m_Offset.x - box.m_Size.x/2, .43)
            self.assertGreaterEqual(box.m_Offset.x + box.m_Size.x/2, 3.29)
            self.assertLess(box.m_Size.y, .49)

    @unittest.skipUnless(os.environ.get("MAO_LAYOUT_STAGE"), "requires patched game scenes")
    def test_event_text_and_checkbox_share_disjoint_rows(self):
        import UnityPy
        scene = UnityPy.load((Path(os.environ["MAO_LAYOUT_STAGE"]) / "level11").read_bytes()).file.objects
        rows = []
        for index, path_id in enumerate((327, 328, 310, 329, 302, 325)):
            box = scene[path_id].read()
            game_object = scene[box.m_GameObject.m_PathID].read()
            self.assertEqual(game_object.m_Name, f"Galka ({index})")
            transform = scene[game_object.m_Component[0].component.m_PathID].read()
            label = next(obj.read() for obj in scene.values() if obj.type.name == "GameObject" and
                         obj.read().m_Name == f"text{index + 1}")
            text_transform = scene[label.m_Component[0].component.m_PathID].read()
            self.assertEqual(transform.m_Father.m_PathID, text_transform.m_Father.m_PathID)
            left = transform.m_LocalPosition.x + box.m_Offset.x - box.m_Size.x / 2
            right = left + box.m_Size.x
            self.assertLess(left, text_transform.m_LocalPosition.x)
            self.assertGreater(right, transform.m_LocalPosition.x + .45)
            y = transform.m_LocalPosition.y + box.m_Offset.y
            rows.append((y - box.m_Size.y / 2, y + box.m_Size.y / 2))
            self.assertLess(rows[-1][0], text_transform.m_LocalPosition.y)
            self.assertGreater(rows[-1][1], text_transform.m_LocalPosition.y)
        self.assertTrue(all(rows[i][0] > rows[i+1][1] for i in range(5)))

    def test_personnel_actions_fit_on_one_line(self):
        rows = json.loads((HERE / 'scenes.zh-CN.json').read_text('utf8'))['level14']
        actions = {offset: value for obj, offset, value in rows if obj == 2245}
        for offset in (60, 84, 124, 148, 172, 200, 228, 252, 276, 300, 324):
            label = actions[offset]
            self.assertTrue(label and all('\u3400' <= c <= '\u9fff' for c in label))
            # The narrowest of these buttons has room for 1.60 world units.
            self.assertLess(len(label) * 2.7 * .078 * .97, 1.60 - .20)

    @unittest.skipUnless(os.name == 'nt', 'the shipped formatter is compiled with Windows .NET Framework')
    def test_compiled_formatter(self):
        harness = r'''
using System;
using Nostalgames.ZhCN;
class Check {
    static void Require(bool value) { if (!value) throw new Exception("layout regression"); }
    static void Main() {
        string sample = "收入 +0.6，情报人员 +0.2，|军力 +0.5|" +
            "<color=#DC143C>毛泽东逝世后：</color>民众支持度 +0.5，思想自由化 +1.0。";
        int col = 25;
        string result = ChineseLayout.PrepareInt(sample, ref col);
        Require(col == Int32.MaxValue && result.Contains("<color=#DC143C>") && result.Contains("</color>"));
        Require(result.Replace("|","").Replace(" ","") == sample.Replace("|","").Replace(" ",""));
        float width = 25;
        Require(ChineseLayout.PrepareFloat(sample, ref width) == result && width == Single.MaxValue);
        col = 12;
        result = ChineseLayout.PrepareInt("他说：“美国 GDP 为−10.5%。”\r\n制度A|{1:F1}。", ref col);
        Require(result.Contains("−10.5%") && result.Contains("{1:F1}"));
        foreach (string line in result.Split('|')) {
            Require(line.Length > 0 && "。，：）”".IndexOf(line[0]) < 0);
            Require("（“".IndexOf(line[line.Length-1]) < 0);
        }
        foreach (string expression in new[] {">39", "<80", ">=15", "≤−0.5%", "<{0:F1}%"}) {
            col = 10;
            result = ChineseLayout.PrepareInt("外交声望" + expression, ref col);
            Require(result == "外交声望|" + expression);
            Require(ChineseLayout.PrepareInt(result, ref col) == result);
            width = 10;
            Require(ChineseLayout.PrepareFloat("外交声望" + expression, ref width) == result);
            Require(ChineseLayout.PrepareFloat(result, ref width) == result);
        }
        col = 18;
        Require(ChineseLayout.PrepareInt("原文 { 与 }\r\n\r\n下一段", ref col).Contains("||"));
        col = 20;
        Require(ChineseLayout.PrepareInt("English / Русский", ref col) == "English / Русский" && col == 20);
        col = 3;
        Require(ChineseLayout.PrepareInt("短行", ref col) == "短行" && col == 3);
    }
}'''
        run_formatter_test(harness)

    @unittest.skipUnless(os.name == 'nt', 'the shipped formatter uses Windows .NET Framework')
    def test_saved_confirmation_follows_slot_and_menu(self):
        run_formatter_test(r'''
using System;
using System.Threading;
using Nostalgames.ZhCN;
class Check {
    static void Equal(string expected, string actual) {
        if (actual != expected) throw new Exception(expected + " != " + actual);
    }
    static void Main() {
        object menu = new object(), nextMenu = new object();
        const string row = "日期：1976-5-1", saved = row + "\n已保存。";
        Equal(saved, ChineseLayout.SavedConfirmation(saved, menu, 1));
        Equal(saved, ChineseLayout.SaveListBackground("", menu));
        Equal(saved, ChineseLayout.SaveRowDetails(row, menu, 1));
        Equal(row, ChineseLayout.SaveRowDetails(row, nextMenu, 1));
        Equal(row, ChineseLayout.SaveRowDetails(row, menu, 2));
        Equal(row, ChineseLayout.SaveRowDetails(row, menu, 1));
        Equal("", ChineseLayout.SaveListBackground("", menu));
        ChineseLayout.SavedConfirmation(saved, menu, 1);
        ChineseLayout.ForgetDeletedSave(menu, 2);
        Equal(saved, ChineseLayout.SaveRowDetails(row, menu, 1));
        ChineseLayout.ForgetDeletedSave(menu, 1);
        Equal(row, ChineseLayout.SaveRowDetails(row, menu, 1));
        Equal("Дата\nСохранено.", ChineseLayout.SavedConfirmation("Дата\nСохранено.", menu, 1));
        Equal("Дата", ChineseLayout.SaveRowDetails("Дата", menu, 1));
        Equal("甲 乙\n已保存。", ChineseLayout.SavedConfirmation("甲|乙\n已保存。", menu, 3));
        Thread.Sleep(5100);
        Equal(saved, ChineseLayout.SaveRowDetails(row, menu, 3));
        Equal("", ChineseLayout.SaveListBackground("", menu));
        Equal(row, ChineseLayout.SaveRowDetails(row, menu, 3));
    }
}
''')

    @unittest.skipUnless(os.name == 'nt', 'compile the shipped Windows formatter')
    def test_debt_projection_at_settlement_boundaries(self):
        run_formatter_test(r'''
using System;
using Nostalgames.ZhCN;
class Check {
    static void Verify(int day, int month, int year, int debt, int leader, string expected) {
        int[] state = new int[70];
        state[19] = day; state[20] = month; state[21] = year; state[69] = debt;
        if (ChineseLayout.DebtBudgetCost(state, leader) != "下次国债扣款\n预算 " + expected)
            throw new Exception(day + "/" + month + "/" + year + " debt " + debt + " leader " + leader);
    }
    static void Main() {
        Verify(4, 2, 1976, 0, 1, "0.0");
        Verify(13, 1, 1980, 39, 1, "0.2");
        Verify(13, 1, 1980, 40, 1, "0.1");
        Verify(27, 2, 1983, 39, 1, "0.3");
        Verify(27, 2, 1983, 40, 1, "0.2");
        Verify(27, 1, 1983, 80, 3, "0.0");
        Verify(28, 1, 1983, 80, 3, "0.3");
        Verify(31, 12, 1982, 39, 1, "0.3");
        Verify(30, 12, 1979, 1, 3, "0.0");
    }
}
''')

    @unittest.skipUnless(os.name == 'nt', 'the shipped formatter is compiled with Windows .NET Framework')
    def test_trade_penalty_magnitude(self):
        run_formatter_test(r'''
using System;
using Nostalgames.ZhCN;
class Check {
    static void Verify(int difference, int divisor, string expected) {
        string[] parts = {"前一行", "\n两周变化：−", (difference / divisor).ToString(), ".",
                          Math.Abs(difference / (divisor / 10) % 10).ToString()};
        if (ChineseLayout.FormatTradePenalty(parts) != "前一行\n两周变化：" + expected)
            throw new Exception(difference + " / " + divisor);
    }
    static void Main() {
        Verify(-45, 20, "−2.2");
        Verify(-45, 30, "−1.5");
        Verify(-45, 40, "−1.1");
        Verify(-4, 20, "−0.2");
        Verify(-1, 20, "0.0");
        Verify(0, 20, "0.0");
        Verify(-10, 10, "−1.0");
        Verify(-1, 10, "−0.1");
    }
}''')

    @unittest.skipUnless(os.environ.get('MAO_LAYOUT_STAGE'), 'set MAO_LAYOUT_STAGE to read built Unity scenes')
    def test_built_event_title_and_action_array(self):
        import UnityPy
        from build import read_unity_string
        stage = Path(os.environ['MAO_LAYOUT_STAGE'])
        event = UnityPy.load((stage / 'level11').read_bytes()).file.objects
        self.assertEqual(event[359].read().m_GameObject.m_PathID, 36)
        self.assertAlmostEqual(event[359].read().m_CharacterSize, .074)
        self.assertAlmostEqual(event[359].read().m_LineSpacing, .78)
        self.assertAlmostEqual(event[160].read().m_LocalPosition.y, 4.484, places=5)
        self.assertAlmostEqual(event[130].read().m_LocalPosition.y, 3.72, places=5)
        save = UnityPy.load((stage / 'level12').read_bytes()).file.objects
        load = UnityPy.load((stage / 'level13').read_bytes()).file.objects
        self.assertAlmostEqual(save[21].read().m_LocalPosition.y, load[31].read().m_LocalPosition.y, places=5)
        for objects, mesh_id, owner in ((save, 48, 5), (load, 51, 15)):
            mesh = objects[mesh_id].read()
            self.assertEqual(mesh.m_GameObject.m_PathID, owner)
            self.assertAlmostEqual(mesh.m_CharacterSize, .051, places=5)
            self.assertAlmostEqual(mesh.m_LineSpacing, .91, places=5)
        raw = UnityPy.load((stage / 'level14').read_bytes()).file.objects[2245].get_raw_data()
        pos = 36
        labels = []
        for _ in range(17):
            word, size = read_unity_string(raw, pos)
            labels.append(word)
            pos += size
        self.assertEqual(labels[5:8], ['调入中央军委', '调任外交部', '任命为总理'])
        self.assertFalse(any('|' in word for word in labels))


if __name__ == '__main__':
    unittest.main()
