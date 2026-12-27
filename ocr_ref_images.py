import asyncio, os
from winsdk.windows.storage import StorageFile, FileAccessMode
from winsdk.windows.graphics.imaging import BitmapDecoder
from winsdk.windows.media.ocr import OcrEngine
from winsdk.windows.globalization import Language

folder = r"C:\Users\hp\AppData\Local\Temp\opencode\nexus_ref_images"
outdir = r"E:\Projectmark43\project nexus\ocr_ref"
os.makedirs(outdir, exist_ok=True)

async def main():
    engine = OcrEngine.try_create_from_language(Language("en-US"))
    if engine is None:
        raise SystemExit("No OCR engine")
    for name in sorted(os.listdir(folder)):
        if not name.lower().endswith((".jpeg", ".jpg", ".png")):
            continue
        path = os.path.join(folder, name)
        f = await StorageFile.get_file_from_path_async(path)
        stream = await f.open_async(FileAccessMode.READ)
        decoder = await BitmapDecoder.create_async(stream)
        bitmap = await decoder.get_software_bitmap_async()
        result = await engine.recognize_async(bitmap)
        out = os.path.join(outdir, os.path.splitext(name)[0] + ".txt")
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(result.text)
        print(f"{name}\t{len(result.text)} chars", flush=True)
        stream.close()

asyncio.run(main())
