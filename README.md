# 画像一括処理ツール

Python + Pillowで作成した画像のリサイズ・圧縮・形式変換ツールです。
マルチスレッド処理により高速に大量の画像を処理できます。

## 機能

- **リサイズ**: 最大幅・最大高さを指定してアスペクト比を維持したままリサイズ
- **圧縮**: 品質を指定して画像を圧縮（JPEG/WebP）
- **形式変換**: JPEG、PNG、WebP形式に対応
- **マルチスレッド処理**: 複数の画像を並列処理して高速化
- **進捗バー表示**: リアルタイムで処理状況を確認
- **元画像保持**: 元画像は保持し、出力先ディレクトリに保存

## インストール

```bash
# 依存パッケージのインストール
pip install -r requirements.txt
```

## 使用方法

### 基本的な使い方

```bash
python image_processor.py <入力ディレクトリ> <出力ディレクトリ> [オプション]
```

### オプション

| オプション | 説明 | デフォルト |
|-----------|------|-----------|
| `--width` | 最大幅（ピクセル） | なし |
| `--height` | 最大高さ（ピクセル） | なし |
| `--quality` | 圧縮品質（1-100） | 85 |
| `--format` | 出力形式（jpeg/png/webp） | jpeg |
| `--threads` | スレッド数 | 4 |

### 使用例

#### 1. 基本的な変換（JPEG品質85）

```bash
python image_processor.py input_images/ output_images/
```

#### 2. 幅800pxにリサイズしてWebPに変換

```bash
python image_processor.py input/ output/ --width 800 --format webp
```

#### 3. 高品質JPEG（品質95）に変換

```bash
python image_processor.py input/ output/ --quality 95
```

#### 4. 800x600以内にリサイズしてPNG変換

```bash
python image_processor.py input/ output/ --width 800 --height 600 --format png
```

#### 5. 8スレッドで高速処理

```bash
python image_processor.py input/ output/ --threads 8
```

#### 6. サムネイル作成（300x300）

```bash
python image_processor.py photos/ thumbnails/ --width 300 --height 300 --quality 80
```

## サポートされている入力形式

- JPEG (.jpg, .jpeg)
- PNG (.png)
- WebP (.webp)
- BMP (.bmp)
- GIF (.gif)
- TIFF (.tiff)

## 出力形式

- **JPEG**: 高い圧縮率、写真に適している
- **PNG**: ロスレス圧縮、透明度が必要な画像に適している
- **WebP**: 優れた圧縮率とモダンな形式

## 処理の特徴

### アスペクト比の維持

リサイズ時はアスペクト比を維持します。幅または高さのいずれかのみを指定した場合、もう一方は自動計算されます。

### 透明度の処理

- **JPEG変換時**: 透明部分は白背景に変換されます
- **PNG/WebP変換時**: 透明度は保持されます

### マルチスレッド処理

複数の画像を並列処理することで、大量の画像を高速に処理できます。スレッド数はCPUコア数に応じて調整してください。

## ディレクトリ構造の例

```
project/
├── image_processor.py      # メインスクリプト
├── requirements.txt        # 依存パッケージ
├── README.md              # このファイル
├── input_images/          # 入力画像ディレクトリ
│   ├── photo1.jpg
│   ├── photo2.png
│   └── subfolder/
│       └── photo3.jpg
└── output_images/         # 出力画像ディレクトリ（自動作成）
    ├── photo1.jpg
    ├── photo2.jpg
    └── subfolder/
        └── photo3.jpg
```

## パフォーマンスのヒント

1. **スレッド数**: CPUコア数に応じて調整（通常は4-8が最適）
2. **品質設定**:
   - Web用: 80-85
   - 印刷用: 90-95
   - サムネイル: 70-80
3. **WebP形式**: 同等品質でJPEGより25-35%小さいファイルサイズ

## ライセンス

MIT License

## 必要な環境

- Python 3.7以上
- Pillow 10.0.0以上
- tqdm 4.66.0以上
