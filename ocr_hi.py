import asyncio, os, textwrap
from winsdk.windows.storage import StorageFile, FileAccessMode
from winsdk.windows.graphics.imaging import BitmapDecoder
from winsdk.windows.media.ocr import OcrEngine
from winsdk.windows.globalization import Language

folder = r"E:\Projectmark43\project nexus\hi"
outdir = r"E:\Projectmark43\project nexus\hi_ocr"
os.makedirs(outdir, exist_ok=True)

async def main():
    e = OcrEngine.try_create_from_language(Language("en-US"))
    for n in sorted(os.listdir(folder)):
        if not n.endswith(".png"):
            continue
        sf = await StorageFile.get_file_from_path_async(os.path.join(folder, n))
        s = await sf.open_async(FileAccessMode.READ)
        d = await BitmapDecoder.create_async(s)
        b = await d.get_software_bitmap_async()
        t = (await e.recognize_async(b)).text
        with open(os.path.join(outdir, n + ".txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(textwrap.wrap(t, 110, break_long_words=False, break_on_hyphens=False)))
        print(n, len(t), flush=True)
        s.close()

asyncio.run(main())
