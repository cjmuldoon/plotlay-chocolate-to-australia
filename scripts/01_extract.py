"""Pull the cocoa rows out of FAOSTAT's bulk files (CC BY 4.0) into small CSVs.
   python3 -I py/01_extract.py raw data
Keeps every row whose item is a cocoa item (cocoa beans 661, cocoa paste 662, husks and shells 663, cocoa butter 664,
cocoa powder and cake 665, chocolate products 666) from: production (QCL), trade by country (TCL) and the detailed
trade matrix (TM)."""
import csv, io, sys, zipfile, os

raw, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
COCOA = {"661", "662", "663", "664", "665", "666"}
FILES = [
    ('Production_Crops_Livestock_E_All_Data_(Normalized)', 'qcl_cocoa.csv'),
    ('Trade_CropsLivestock_E_All_Data_(Normalized)', 'tcl_cocoa.csv'),
    ('Trade_DetailedTradeMatrix_E_All_Data_(Normalized)', 'tm_cocoa.csv'),
]
for name, dst in FILES:
    z = zipfile.ZipFile(os.path.join(raw, name + '.zip'))
    with z.open(name + '.csv') as f, open(os.path.join(out, dst), 'w', newline='') as g:
        r = csv.reader(io.TextIOWrapper(f, encoding='utf-8', errors='replace'))
        head = next(r)
        ic = head.index('Item Code')
        w = csv.writer(g); w.writerow(head)
        n = 0
        for row in r:
            if row[ic] in COCOA:
                w.writerow(row); n += 1
    print(dst, n, head)
