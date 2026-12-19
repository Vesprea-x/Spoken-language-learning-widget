"""Add the compiled DEX to the resource APK before alignment and signing."""
import sys
from zipfile import ZipFile, ZIP_DEFLATED

base, dex, output = sys.argv[1:]
with ZipFile(base) as source, ZipFile(output, "w") as target:
    for item in source.infolist():
        target.writestr(item, source.read(item.filename))
    target.write(dex, "classes.dex", compress_type=ZIP_DEFLATED)
