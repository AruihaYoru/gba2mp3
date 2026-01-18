import os
import shutil
import subprocess
import sys

def main():
    print("--- GBA Media Player Builder ---")
    
    # プロジェクト名の入力
    music_name = input("Enter Music Name: ").strip()
    if not music_name:
        print("Error: Music Name is required.")
        sys.exit(1)

    # 1. ユーザー待機
    input("\n1. inputフォルダに、input.pngとinput.mp3を配置してください（Enterを押して続行...）")

    # 入力ファイルのパス
    input_mp3 = os.path.join("input", "input.mp3")
    input_png = os.path.join("input", "input.png")

    # ファイルの存在確認
    if not os.path.exists(input_mp3) or not os.path.exists(input_png):
        print(f"Error: {input_mp3} または {input_png} が見つかりません。")
        sys.exit(1)

    # ---------------------------------------------------------
    # アセットの変換処理 (assetディレクトリを作業場とする)
    # ---------------------------------------------------------
    
    # 2. 音声のコピーと変換
    print("\n2. 音声データを変換中...")
    asset_mp3 = os.path.join("asset", "input.mp3")
    shutil.copy(input_mp3, asset_mp3)
    # assetディレクトリ内で sound_to_h.py を実行 (引数なし)
    subprocess.run(["python", "sound_to_h.py"], cwd="asset", check=True)

    # 3. 画像のコピーと変換
    print("3. 画像データを変換中...")
    asset_png = os.path.join("asset", "input.png")
    shutil.copy(input_png, asset_png)
    # assetディレクトリ内で image_to_h.py を実行 (引数なし)
    subprocess.run(["python", "image_to_h.py"], cwd="asset", check=True)

    # 4. 作業場に残った素材(mp3, png)の削除
    print("4. 作業用アセットを削除中...")
    os.remove(asset_mp3)
    os.remove(asset_png)


    # ---------------------------------------------------------
    # プロジェクトフォルダの作成とファイルの配置
    # ---------------------------------------------------------
    
    # [MusicName] フォルダの作成 (あれば一度削除してクリーンにする)
    if os.path.exists(music_name):
        shutil.rmtree(music_name)
    
    include_dir = os.path.join(music_name, "include")
    source_dir = os.path.join(music_name, "source")
    os.makedirs(include_dir)
    os.makedirs(source_dir)

    # 生成されたヘッダーファイルのパス
    asset_sound_h = os.path.join("asset", "sound_data.h")
    asset_image_h = os.path.join("asset", "image_data.h")

    # [MusicName]にて 1 & 2. ヘッダーファイルのコピー
    print(f"\n[MusicName] 作成中: {music_name}/")
    print("1-2. ヘッダーファイルを include/ にコピー...")
    dest_sound_h = os.path.join(include_dir, "sound_data.h")
    dest_image_h = os.path.join(include_dir, "image_data.h")
    shutil.copy(asset_sound_h, dest_sound_h)
    shutil.copy(asset_image_h, dest_image_h)

    # [MusicName]にて 3. 元のヘッダーファイルを削除
    print("3. 作業用ヘッダーファイルを削除...")
    os.remove(asset_sound_h)
    os.remove(asset_image_h)

    # template/より 1 & 2. テンプレートのコピー
    print("\ntemplate/より 1-2. ソースコードとMakefileをコピー...")
    shutil.copy(os.path.join("template", "main.c"), os.path.join(source_dir, "main.c"))
    shutil.copy(os.path.join("template", "Makefile"), os.path.join(music_name, "Makefile"))


    # ---------------------------------------------------------
    # ビルド処理 (makeの実行)
    # ---------------------------------------------------------
    
    # MusicName/にて 1. makeを実行
    print(f"\nMusicName/にて 1. makeを実行中...")
    try:
        # cwd=music_name で、そのフォルダ内でmakeを実行する
        subprocess.run(["make"], cwd=music_name, check=True)
        print("\n========================================")
        print(f" ビルド成功！")
        print(f" {music_name}/ フォルダ内に .gba ファイルが作成されました。")
        print("========================================")
    except FileNotFoundError:
        print("\nError: 'make' コマンドが見つかりません。devkitProのパスが通っているか確認してください。")
        sys.exit(1)
    except subprocess.CalledProcessError:
        print("\nError: ビルド(make)中にエラーが発生しました。")
        sys.exit(1)

if __name__ == "__main__":
    main()