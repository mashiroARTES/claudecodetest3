#!/usr/bin/env python3
"""
画像処理ツールの使用例
"""

from image_processor import ImageProcessor


def example1_basic_conversion():
    """例1: 基本的な変換"""
    print("=== 例1: 基本的な変換 ===")
    processor = ImageProcessor(
        input_dir="input_images",
        output_dir="output_images",
        quality=85,
        output_format="JPEG"
    )
    processor.process_all()


def example2_resize_and_webp():
    """例2: リサイズしてWebPに変換"""
    print("\n=== 例2: リサイズしてWebPに変換 ===")
    processor = ImageProcessor(
        input_dir="input_images",
        output_dir="output_images/webp",
        max_width=800,
        quality=85,
        output_format="WEBP",
        max_workers=8
    )
    processor.process_all()


def example3_thumbnail():
    """例3: サムネイル作成"""
    print("\n=== 例3: サムネイル作成 ===")
    processor = ImageProcessor(
        input_dir="input_images",
        output_dir="output_images/thumbnails",
        max_width=300,
        max_height=300,
        quality=80,
        output_format="JPEG",
        max_workers=4
    )
    processor.process_all()


def example4_high_quality_png():
    """例4: 高品質PNG変換"""
    print("\n=== 例4: 高品質PNG変換 ===")
    processor = ImageProcessor(
        input_dir="input_images",
        output_dir="output_images/png",
        output_format="PNG",
        max_workers=4
    )
    processor.process_all()


if __name__ == "__main__":
    # 実行する例を選択（コメントアウトを外して実行）

    # example1_basic_conversion()
    # example2_resize_and_webp()
    # example3_thumbnail()
    # example4_high_quality_png()

    print("example.py: 実行する例のコメントアウトを外してください")
