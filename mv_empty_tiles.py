import argparse
from pathlib import Path
import rasterio
import numpy as np
import shutil
from multiprocessing import Pool, Manager
from tqdm import tqdm

def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Process raster files and move empty ones.")
    parser.add_argument("-i", "--input", required=True, type=str, help="Input directory containing raster files.")
    parser.add_argument("-o", "--output", required=True, type=str, help="Output directory for empty rasters.")
    parser.add_argument("-l", "--log", required=True, type=str, help="Log file path.")
    return parser.parse_args()

def is_empty_raster(raster_path):
    """Check if a raster tile is empty (all values are NoData (-32767))."""
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='YES'):
        with rasterio.open(raster_path, sharing=True) as src:
            nodata_value = src.nodata if src.nodata is not None else -32767
            
            # Read a small portion of the image first (100x100 pixels)
            sample = src.read(1, window=((0, min(100, src.height)), (0, min(100, src.width))), masked=True)
            
            # If sample is nodata, check full raster
            if np.all(sample.filled(nodata_value) == nodata_value):
                data = src.read(1, masked=True)
                return np.all(data.filled(nodata_value) == nodata_value)
    
    return False

def process_tile(args):
    """Process a single tile: check if empty and move parent directory if necessary."""
    tile_path, output_dir, progress_queue = args
    parent_dir = tile_path.parent
    dest_dir = output_dir / parent_dir.name

    if is_empty_raster(tile_path):
        if not dest_dir.exists():
            shutil.move(str(parent_dir), str(dest_dir))
            progress_queue.put(1)
            return str(dest_dir)
        else:
            # Optional: handle name conflict (e.g., skip or rename)
            progress_queue.put(1)
            return f"Skipped (already exists): {str(dest_dir)}"

    progress_queue.put(1)
    return None

def main():
    """Main function to handle multiprocessing and logging."""
    args = parse_arguments()

    input_dir = Path(args.input)
    output_dir = Path(args.output)
    log_file = Path(args.log)

    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    raster_files = list(input_dir.rglob("*Overview.tif"))

    if not raster_files:
        print("None found")
        return

    print(f"Found {len(raster_files)} raster files. Processing with 25 workers...")

    with Manager() as manager:
        progress_queue = manager.Queue()
        with Pool(processes=25) as pool:
            with tqdm(total=len(raster_files), desc="Processing Tiles", unit="tile") as pbar:
                moved_files = []
                for result in pool.imap_unordered(process_tile, [(tile, output_dir, progress_queue) for tile in raster_files]):
                    moved_files.append(result) if result else None
                    pbar.update(progress_queue.get())  # Update progress bar

    # Write log file for moved tiles
    moved_files = [f for f in moved_files if f is not None]
    with log_file.open("w") as log:
        log.write("\n".join(moved_files) + "\n")

    print(f"✅ Log of {len(moved_files)} empty tile directories saved to: \n{log_file}")

if __name__ == "__main__":
    main()
