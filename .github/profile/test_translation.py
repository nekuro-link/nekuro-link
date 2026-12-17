"""Exercise synchronization without editing the public profile."""

import sys
import unittest
from unittest.mock import Mock, patch
import render
import translate as tr


class TranslationTests(unittest.TestCase):
    def test_reorder_and_change(self):
        cfg = {
            "intro": ["一", "二"],
            "projects": [
                ("cam", "相机", "新功能"),
                ("map", "定位", "旧功能"),
                ("map", "定位", "新功能"),
                ("book", "ROS", "Demo"),
            ],
        }
        cache = {
            "intro": {"一二": "My bio"},
            "title": {"定位": "Location", "相机": "Camera", "已移除": "Removed"},
            "description": {"旧功能": "Old feature"},
        }
        engine = Mock(return_value="New feature")
        new = tr.refresh(cfg, cache, engine)
        engine.assert_called_once_with("description", "新功能")
        self.assertNotIn("已移除", new["title"])
        self.assertEqual(
            tr.english(cfg, new)["projects"][0], ("cam", "Camera", "New feature")
        )
        cfg["projects"].reverse()
        self.assertEqual(tr.refresh(cfg, new, engine), new)
        engine.assert_called_once()

    def test_intro_changes(self):
        cfg = {"intro": ["新简介"], "projects": []}
        engine = Mock(return_value="New bio")
        new = tr.refresh(cfg, {"intro": {"旧简介": "Previous bio"}}, engine)
        engine.assert_called_once_with("intro", "新简介")
        self.assertEqual(tr.english(cfg, new)["intro"], ["New bio"])

    def test_technical_name_retry(self):
        with patch.object(
            tr, "generate", side_effect=["Use the autopilot.", "Use TECH0X."]
        ):
            self.assertEqual(tr.translate("description", "使用 PX4 飞控。"), "Use PX4.")

    def test_bad_output(self):
        for result in ("", "中文", "Use the flight controller.", "<think>"):
            with (
                self.subTest(result=result),
                patch.object(tr, "generate", return_value=result),
            ):
                with self.assertRaises(ValueError):
                    tr.translate("description", "使用 PX4 飞控。")


def live():
    cfg = render.load_config()
    cfg["intro"] = ["我喜欢研究无人机定位，也喜欢用相机记录飞行。"]
    cfg["projects"] = [
        ("map", "无人机定位测试", "利用 FAST-LIO2 和 ROS 向 PX4 发送实时定位数据。")
    ]
    cfg["projects"].append(
        ("cam", "Tracking", "用 YOLOv8s 和 BoT-SORT 跟踪移动目标并控制云台。")
    )
    new = tr.refresh(cfg, {}, tr.translate)
    en = tr.english(cfg, new)
    for kind, sentence in tr.fields(en):
        print(kind, sentence)
        if tr.HAN.search(sentence):
            raise ValueError("Untranslated sample")
    for theme in ("night", "day"):
        for small in (False, True):
            render.make(en, theme, small, True)


if __name__ == "__main__":
    if "--live" in sys.argv:
        live()
    else:
        unittest.main()
