import xarray as xr
from pathlib import Path
import numpy as np

folder = Path("AgriBridge_Datasets/Raw/IMD_Rainfall")
files = sorted(folder.glob("RF25_ind*_rfp25.nc"))

reference = None

for path in files:
    with xr.open_dataset(path) as ds:
        time = ds["TIME"].values
        lat = ds["LATITUDE"].values
        lon = ds["LONGITUDE"].values
        rain = ds["RAINFALL"]

        print("\nFILE:", path.name)
        print("DATE RANGE:", str(time[0])[:10], "to", str(time[-1])[:10])
        print("NUMBER OF DAYS:", len(time))
        print("GRID:", len(lat), "x", len(lon))
        print("RAINFALL UNIT:", rain.attrs.get("units"))
        print("GRID COORDINATES:", lat[0], "to", lat[-1], "|", lon[0], "to", lon[-1])

        if reference is None:
            reference = (lat.copy(), lon.copy())
            print("REFERENCE GRID: established")
        else:
            print("SAME GRID AS FIRST FILE:",
                  np.array_equal(lat, reference[0]) and
                  np.array_equal(lon, reference[1]))

