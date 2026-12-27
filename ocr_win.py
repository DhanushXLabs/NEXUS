import asyncio, os
from winsdk.windows.storage import StorageFile, FileAccessMode
from winsdk.windows.graphics.imaging import BitmapDecoder
from winsdk.windows.media.ocr import OcrEngine
from winsdk.windows.globalization import Language

folder = r"E:\Projectmark43\project nexus\rendered"
outdir = r"E:\Projectmark43\project nexus\ocr"
os.makedirs(outdir, exist_ok=True)

async def main():
    engine = OcrEngine.try_create_from_language(Language("en-US"))
    if engine is None:
        raise SystemExit("No OCR engine")
    for name in sorted(os.listdir(folder)):
        if not name.lower().endswith(".png"):
            continue
        path = os.path.join(folder, name)
        f = await StorageFile.get_file_from_path_async(path)
        stream = await f.open_async(FileAccessMode.READ)
        decoder = await BitmapDecoder.create_async(stream)
        bitmap = await decoder.get_software_bitmap_async()
        result = await engine.recognize_async(bitmap)
        text = result.text
        with open(os.path.join(outdir, os.path.splitext(name)[0] + ".txt"), "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"{name}\t{len(text)} chars", flush=True)
        stream.close()

asyncio.run(main())
