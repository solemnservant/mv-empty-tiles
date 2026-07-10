# Define the input directory containing the mosaic raster files
INPUT_PATH="/mnt/SUMMIT/DO2S/SDO2_OY2_DGED5/PGC/PGC_Australia/Output/s32e115/VerticalRegistration/Output"

# Define the output directory where the processed files will be stored (hidden directory)
OUTPUT_PATH="/mnt/SUMMIT/DO2S/SDO2_OY2_DGED5/PGC/PGC_Australia/Output/s32e115/VerticalRegistration/Output.hide"

# Define the log file path where the processing status will be recorded
LOG_FILE="/mnt/SUMMIT/DO2S/SDO2_OY2_DGED5/PGC/PGC_Australia/Output/s32e115/VerticalRegistration/sdo2_oy2_pgc_australia_s32e115_hide_fail_vn_250616_dom.txt"

#//////////////////////////////////////////////////////////////////////////
#                        ****  DO NOT UPDATE ****
#//////////////////////////////////////////////////////////////////////////

#!/bin/bash
#SBATCH --job-name=process_raster
#SBATCH --output=process_raster.out
#SBATCH --error=process_raster.err
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=25
#SBATCH --time=01:00:00

PY='/mnt/bulldog/DOM/env/qc_report/bin/python3.11'

# # Define variables
# CONTAINER_PATH="/mnt/bulldog/DOM/Scripts/File_Transfer/mv_empty_tiles/mv_empty_tiles.sif"  # Path to the Singularity container

# # Execute the Singularity container with variables
$PY '/mnt/bulldog/DOM/Scripts/File_Transfer/mv_empty_tiles/mv_empty_tiles.py' -i "$INPUT_PATH" -o "$OUTPUT_PATH" -l "$LOG_FILE"
# singularity exec --bind /mnt/:/mnt/ "$CONTAINER_PATH" python3 app/mv_empty_tiles.py -i "$INPUT_PATH" -o "$OUTPUT_PATH" -l "$LOG_FILE"
