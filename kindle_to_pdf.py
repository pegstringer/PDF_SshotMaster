#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kindle Screenshot to PDF Converter
Kindleのページを自動的にスクリーンショットして1つのPDFにまとめるツール
"""

import pyautogui
import time
import os
from datetime import datetime
from PIL import Image
import keyboard


class KindleScreenshotCapture:
    def __init__(self, output_dir="screenshots"):
        """
        初期化

        Args:
            output_dir: スクリーンショットを保存するディレクトリ
        """
        self.output_dir = output_dir
        self.screenshots = []
        self.click_position = None
        self.screenshot_region = None

        # 出力ディレクトリを作成
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def set_screenshot_region(self):
        """
        スクリーンショットする範囲を設定
        ユーザーがマウスで範囲を選択
        """
        print("\n=== スクリーンショット範囲の設定 ===")
        print("1. Kindleアプリを開いてください")
        print("2. スクリーンショットしたい範囲の左上隅にマウスを移動してください")
        input("準備ができたらEnterキーを押してください...")

        # 3秒待機
        for i in range(3, 0, -1):
            print(f"{i}秒後に左上隅の位置を記録します...")
            time.sleep(1)

        # 左上隅の位置を取得
        top_left = pyautogui.position()
        print(f"左上隅の位置: {top_left}")

        print("\n3. スクリーンショットしたい範囲の右下隅にマウスを移動してください")
        input("準備ができたらEnterキーを押してください...")

        # 3秒待機
        for i in range(3, 0, -1):
            print(f"{i}秒後に右下隅の位置を記録します...")
            time.sleep(1)

        # 右下隅の位置を取得
        bottom_right = pyautogui.position()
        print(f"右下隅の位置: {bottom_right}")

        # 範囲を計算
        x = top_left[0]
        y = top_left[1]
        width = bottom_right[0] - top_left[0]
        height = bottom_right[1] - top_left[1]

        self.screenshot_region = (x, y, width, height)
        print(f"\nスクリーンショット範囲が設定されました: {self.screenshot_region}")

    def set_click_position(self):
        """
        ページをめくるためのクリック位置を設定
        """
        print("\n=== クリック位置の設定 ===")
        print("次のページに進むためにクリックする位置にマウスを移動してください")
        print("（通常はページの右側または右矢印ボタン）")
        input("準備ができたらEnterキーを押してください...")

        # 3秒待機
        for i in range(3, 0, -1):
            print(f"{i}秒後にクリック位置を記録します...")
            time.sleep(1)

        self.click_position = pyautogui.position()
        print(f"クリック位置が設定されました: {self.click_position}")

    def capture_screenshot(self, page_num):
        """
        指定された範囲のスクリーンショットを撮影

        Args:
            page_num: ページ番号

        Returns:
            保存されたファイルパス
        """
        # スクリーンショットを撮影
        screenshot = pyautogui.screenshot(region=self.screenshot_region)

        # ファイル名を生成
        filename = f"page_{page_num:04d}.png"
        filepath = os.path.join(self.output_dir, filename)

        # 保存
        screenshot.save(filepath)
        print(f"ページ {page_num} をキャプチャしました: {filename}")

        return filepath

    def click_next_page(self):
        """
        次のページに進むためにクリック
        """
        if self.click_position:
            pyautogui.click(self.click_position[0], self.click_position[1])

    def capture_pages(self, wait_time=1.5):
        """
        ページを連続でキャプチャ

        Args:
            wait_time: ページめくり後の待機時間（秒）
        """
        print("\n=== ページキャプチャ開始 ===")
        print("'q'キーを押すと終了します")
        print("5秒後に開始します。Kindleアプリをアクティブにしてください...")
        time.sleep(5)

        page_num = 1

        while True:
            # 'q'キーが押されたら終了
            if keyboard.is_pressed('q'):
                print("\n終了キーが押されました。キャプチャを終了します。")
                break

            # スクリーンショットを撮影
            filepath = self.capture_screenshot(page_num)
            self.screenshots.append(filepath)

            # 次のページに進む
            self.click_next_page()

            # 待機
            time.sleep(wait_time)

            page_num += 1

        print(f"\n合計 {len(self.screenshots)} ページをキャプチャしました")

    def create_pdf(self, output_filename=None):
        """
        キャプチャした画像をPDFにまとめる

        Args:
            output_filename: 出力PDFファイル名（指定しない場合は自動生成）
        """
        if not self.screenshots:
            print("キャプチャされた画像がありません")
            return

        # 出力ファイル名を生成
        if output_filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"kindle_book_{timestamp}.pdf"

        print(f"\nPDFを作成中: {output_filename}")

        # 画像をPILで開く
        images = []
        for img_path in self.screenshots:
            img = Image.open(img_path)
            # RGBに変換（PDFに保存するため）
            if img.mode != 'RGB':
                img = img.convert('RGB')
            images.append(img)

        # PDFとして保存
        if images:
            images[0].save(
                output_filename,
                save_all=True,
                append_images=images[1:],
                resolution=100.0,
                quality=95,
                optimize=True
            )
            print(f"PDFが作成されました: {output_filename}")
            print(f"総ページ数: {len(images)}")

    def cleanup_screenshots(self):
        """
        一時的なスクリーンショットファイルを削除
        """
        response = input("\n一時的なスクリーンショットファイルを削除しますか? (y/n): ")
        if response.lower() == 'y':
            for filepath in self.screenshots:
                if os.path.exists(filepath):
                    os.remove(filepath)
            print("スクリーンショットファイルを削除しました")


def main():
    """
    メイン処理
    """
    print("=" * 50)
    print("Kindle Screenshot to PDF Converter")
    print("=" * 50)

    # インスタンスを作成
    capturer = KindleScreenshotCapture()

    # スクリーンショット範囲を設定
    capturer.set_screenshot_region()

    # クリック位置を設定
    capturer.set_click_position()

    # 待機時間の設定
    wait_time = float(input("\nページめくり後の待機時間（秒）を入力してください [デフォルト: 1.5]: ") or "1.5")

    # ページをキャプチャ
    capturer.capture_pages(wait_time=wait_time)

    # PDFを作成
    output_filename = input("\n出力PDFファイル名を入力してください [デフォルト: 自動生成]: ").strip()
    if not output_filename:
        output_filename = None
    elif not output_filename.endswith('.pdf'):
        output_filename += '.pdf'

    capturer.create_pdf(output_filename)

    # クリーンアップ
    capturer.cleanup_screenshots()

    print("\n処理が完了しました!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nプログラムが中断されました")
    except Exception as e:
        print(f"\nエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
