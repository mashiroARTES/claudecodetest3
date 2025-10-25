#!/usr/bin/env python3
"""
画像一括処理ツール
リサイズ・圧縮・形式変換を高速に実行
"""

import argparse
import os
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional, Tuple, List
from PIL import Image
from tqdm import tqdm


class ImageProcessor:
    """画像処理クラス"""

    SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tiff'}
    OUTPUT_FORMATS = {'JPEG', 'PNG', 'WEBP'}

    def __init__(
        self,
        input_dir: str,
        output_dir: str,
        max_width: Optional[int] = None,
        max_height: Optional[int] = None,
        quality: int = 85,
        output_format: str = 'JPEG',
        max_workers: int = 4
    ):
        """
        初期化

        Args:
            input_dir: 入力ディレクトリ
            output_dir: 出力ディレクトリ
            max_width: 最大幅（None: リサイズなし）
            max_height: 最大高さ（None: リサイズなし）
            quality: 圧縮品質（1-100）
            output_format: 出力形式（JPEG/PNG/WEBP）
            max_workers: スレッド数
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.max_width = max_width
        self.max_height = max_height
        self.quality = quality
        self.output_format = output_format.upper()
        self.max_workers = max_workers

        # 出力形式の検証
        if self.output_format not in self.OUTPUT_FORMATS:
            raise ValueError(f"出力形式は {', '.join(self.OUTPUT_FORMATS)} のいずれかを指定してください")

        # 品質の検証
        if not 1 <= quality <= 100:
            raise ValueError("品質は1-100の範囲で指定してください")

        # 出力ディレクトリの作成
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def get_image_files(self) -> List[Path]:
        """入力ディレクトリから画像ファイルを取得"""
        if not self.input_dir.exists():
            raise FileNotFoundError(f"入力ディレクトリが見つかりません: {self.input_dir}")

        image_files = []
        for file_path in self.input_dir.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in self.SUPPORTED_FORMATS:
                image_files.append(file_path)

        return image_files

    def calculate_resize_dimensions(self, original_size: Tuple[int, int]) -> Tuple[int, int]:
        """
        リサイズ後のサイズを計算（アスペクト比維持）

        Args:
            original_size: 元のサイズ (width, height)

        Returns:
            リサイズ後のサイズ (width, height)
        """
        width, height = original_size

        # リサイズ指定がない場合は元のサイズを返す
        if self.max_width is None and self.max_height is None:
            return original_size

        # アスペクト比を維持しながらリサイズ
        ratio = 1.0

        if self.max_width and width > self.max_width:
            ratio = min(ratio, self.max_width / width)

        if self.max_height and height > self.max_height:
            ratio = min(ratio, self.max_height / height)

        new_width = int(width * ratio)
        new_height = int(height * ratio)

        return new_width, new_height

    def process_image(self, image_path: Path) -> Tuple[bool, str]:
        """
        画像を処理

        Args:
            image_path: 画像ファイルのパス

        Returns:
            (成功フラグ, メッセージ)
        """
        try:
            # 相対パスを取得
            rel_path = image_path.relative_to(self.input_dir)

            # 出力ファイルパスを決定
            output_path = self.output_dir / rel_path.with_suffix(
                self._get_extension(self.output_format)
            )
            output_path.parent.mkdir(parents=True, exist_ok=True)

            # 画像を開く
            with Image.open(image_path) as img:
                # RGBAやPモードの処理
                if self.output_format == 'JPEG':
                    if img.mode in ('RGBA', 'LA', 'P'):
                        # 白背景に変換
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                        img = background
                    elif img.mode != 'RGB':
                        img = img.convert('RGB')

                # リサイズ
                new_size = self.calculate_resize_dimensions(img.size)
                if new_size != img.size:
                    img = img.resize(new_size, Image.Resampling.LANCZOS)

                # 保存
                save_kwargs = {'quality': self.quality, 'optimize': True}

                if self.output_format == 'PNG':
                    save_kwargs = {'optimize': True}
                elif self.output_format == 'WEBP':
                    save_kwargs = {'quality': self.quality, 'method': 6}

                img.save(output_path, self.output_format, **save_kwargs)

            return True, f"処理完了: {rel_path}"

        except Exception as e:
            return False, f"エラー: {image_path.name} - {str(e)}"

    def _get_extension(self, format_name: str) -> str:
        """形式名から拡張子を取得"""
        extensions = {
            'JPEG': '.jpg',
            'PNG': '.png',
            'WEBP': '.webp'
        }
        return extensions.get(format_name, '.jpg')

    def process_all(self):
        """全画像を処理"""
        image_files = self.get_image_files()

        if not image_files:
            print(f"⚠️  処理する画像が見つかりません: {self.input_dir}")
            return

        print(f"📁 入力: {self.input_dir}")
        print(f"📁 出力: {self.output_dir}")
        print(f"🖼️  画像数: {len(image_files)}")
        print(f"⚙️  スレッド数: {self.max_workers}")
        if self.max_width or self.max_height:
            print(f"📐 リサイズ: {self.max_width or '∞'}x{self.max_height or '∞'}")
        print(f"🎨 形式: {self.output_format} (品質: {self.quality})")
        print()

        success_count = 0
        error_count = 0

        # マルチスレッド処理
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # タスクを投入
            futures = {
                executor.submit(self.process_image, img_path): img_path
                for img_path in image_files
            }

            # 進捗バー付きで結果を収集
            with tqdm(total=len(image_files), desc="処理中", unit="枚") as pbar:
                for future in as_completed(futures):
                    success, message = future.result()
                    if success:
                        success_count += 1
                    else:
                        error_count += 1
                        tqdm.write(f"❌ {message}")
                    pbar.update(1)

        print()
        print(f"✅ 成功: {success_count}枚")
        if error_count > 0:
            print(f"❌ 失敗: {error_count}枚")
        print(f"📊 完了率: {success_count / len(image_files) * 100:.1f}%")


def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(
        description='画像一括処理ツール - リサイズ・圧縮・形式変換',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # 基本的な使用法（JPEG品質85で変換）
  %(prog)s input_images/ output_images/

  # 幅800pxにリサイズしてWebPに変換
  %(prog)s input/ output/ --width 800 --format webp

  # 高品質JPEG（品質95）に変換
  %(prog)s input/ output/ --quality 95

  # 800x600以内にリサイズしてPNG変換、8スレッド使用
  %(prog)s input/ output/ --width 800 --height 600 --format png --threads 8
        """
    )

    parser.add_argument('input_dir', help='入力ディレクトリ')
    parser.add_argument('output_dir', help='出力ディレクトリ')
    parser.add_argument('--width', type=int, help='最大幅（px）')
    parser.add_argument('--height', type=int, help='最大高さ（px）')
    parser.add_argument('--quality', type=int, default=85, help='圧縮品質 (1-100, デフォルト: 85)')
    parser.add_argument(
        '--format',
        choices=['jpeg', 'png', 'webp'],
        default='jpeg',
        help='出力形式 (デフォルト: jpeg)'
    )
    parser.add_argument(
        '--threads',
        type=int,
        default=4,
        help='スレッド数 (デフォルト: 4)'
    )

    args = parser.parse_args()

    try:
        processor = ImageProcessor(
            input_dir=args.input_dir,
            output_dir=args.output_dir,
            max_width=args.width,
            max_height=args.height,
            quality=args.quality,
            output_format=args.format,
            max_workers=args.threads
        )

        processor.process_all()

    except Exception as e:
        print(f"❌ エラー: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
