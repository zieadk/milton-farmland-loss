"""Maximum likelihood and SVM in ArcGIS Pro (stand-in while ENVI isn't available).

Run with ArcGIS Pro's Python (needs Spatial Analyst):
  "C:/Program Files/ArcGIS/Pro/bin/Python/envs/arcgispro-py3/python.exe" scripts/arcgis_classify.py [--final] [2005 2015 2025]
--final: the 26-band stack (data/stack/milton_stack26_<yr>.tif) and reviewed v3 points (data/training/v3/train_<yr>_v3.shp)
  -> data/arcgis_final/<yr>/milton_ml_final_<yr>.tif, milton_svm_final_<yr>.tif
Inputs:  data/envi/<yr>/milton_composite_<yr>_nodata.tif (8 bands, -9999 nodata) and train_<yr>_utm.shp (field landcover).
Outputs: data/arcgis/<yr>/milton_ml_arcgis_<yr>.tif and milton_svm_arcgis_<yr>.tif, codes 1-5, 0 = nodata.
ML: Create Signatures + Maximum Likelihood Classification, equal priors, no reject fraction (same as ENVI, threshold None).
SVM: Train Support Vector Machine Classifier, all training points (max samples 0), then Classify Raster;
     its 0-based output is mapped back to our codes through the attribute table's Classvalue field.
"""
import sys, os, shutil
from pathlib import Path
import arcpy
from arcpy.sa import CreateSignatures, MLClassify, ClassifyRaster, TrainSupportVectorMachineClassifier, Con, IsNull, Lookup

ROOT = Path(__file__).resolve().parents[1]
NAMES = {1: "urban", 2: "agriculture", 3: "forest", 4: "water", 5: "bare"}
arcpy.CheckOutExtension("Spatial")
arcpy.env.overwriteOutput = True

FINAL = "--final" in sys.argv
years = [int(a) for a in sys.argv[1:] if a.isdigit()] or [2005, 2015, 2025]
for y in years:
    src = ROOT / f"data/envi/{y}"
    out = ROOT / (f"data/arcgis_final/{y}" if FINAL else f"data/arcgis/{y}"); out.mkdir(parents=True, exist_ok=True)
    work = out / "work"; shutil.rmtree(work, ignore_errors=True); work.mkdir()
    gdb = arcpy.management.CreateFileGDB(str(work), "w.gdb")[0]
    arcpy.env.workspace = arcpy.env.scratchWorkspace = str(work)  # keep intermediate rasters out of data/envi
    comp = str(ROOT / f"data/stack/milton_stack26_{y}.tif") if FINAL else str(src / f"milton_composite_{y}_nodata.tif")
    train = ROOT / f"data/training/v3/train_{y}_v3.shp" if FINAL else src / f"train_{y}_utm.shp"
    tag = "final" if FINAL else "arcgis"
    arcpy.env.snapRaster = comp; arcpy.env.extent = comp; arcpy.env.cellSize = comp
    arcpy.env.outputCoordinateSystem = arcpy.Describe(comp).spatialReference

    # training points with the Esri training-sample fields
    pts = arcpy.management.CopyFeatures(str(train), f"{gdb}/train")[0]
    arcpy.management.AddField(pts, "Classvalue", "LONG"); arcpy.management.AddField(pts, "Classname", "TEXT", field_length=20)
    with arcpy.da.UpdateCursor(pts, ["landcover", "Classvalue", "Classname"]) as cur:
        for r in cur:
            cur.updateRow([r[0], int(r[0]), NAMES[int(r[0])]])
    n = int(arcpy.management.GetCount(pts)[0])

    # maximum likelihood
    gsg = str(work / f"sig_{y}.gsg")
    CreateSignatures(comp, pts, gsg, "COVARIANCE", "Classvalue")
    ml = MLClassify(comp, gsg, "0.0", "EQUAL")
    ml = Con(IsNull(ml), 0, ml)
    ml_tif = str(out / f"milton_ml_{tag}_{y}.tif")
    arcpy.management.CopyRaster(ml, ml_tif, pixel_type="8_BIT_UNSIGNED", nodata_value="0")

    # support vector machine
    ecd = str(work / f"svm_{y}.ecd")
    TrainSupportVectorMachineClassifier(comp, pts, ecd, max_samples_per_class=0)
    raw = ClassifyRaster(comp, ecd)
    raw_tif = str(work / "svm_raw.tif"); raw.save(raw_tif)
    # Classify Raster numbers classes from 0; our codes are in the attribute table's Classvalue field
    svm = Lookup(raw_tif, "Classvalue")
    svm = Con(IsNull(svm), 0, svm)
    svm_tif = str(out / f"milton_svm_{tag}_{y}.tif")
    arcpy.management.CopyRaster(svm, svm_tif, pixel_type="8_BIT_UNSIGNED", nodata_value="0")
    print(y, "training points", n, "->", ml_tif, svm_tif, flush=True)
