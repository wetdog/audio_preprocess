import argparse
import os 
import soundfile as sf
from multiprocessing import Pool
import numpy as np
import struct
import glob
import pandas as pd

from argparse import RawTextHelpFormatter
from tqdm import tqdm


def get_durations(input_file):
    """ Get audio durations using soundfile"""
    try: 
        x, fs = sf.read(input_file)
        metadata = sf.info(input_file)
        duration = metadata.duration
        return (input_file, duration)
    except Exception as e:
        print(input_file)
        return (input_file, float("NaN"))
        

def process_files(input_dir, output_dir, file_ext="wav", n_jobs=os.cpu_count() -1):

    print("Getting audio file durations...")
    audio_files = glob.glob(os.path.join(input_dir, f"**/*.{file_ext}"), recursive=True)
    print(f"Found {len(audio_files)} files...")

    with Pool(processes=n_jobs) as p:
        results = list(tqdm(p.imap(get_durations, audio_files), total=len(audio_files)))

    data_dict = {"files":[], "durations":[]}

    for file, duration in results:
        data_dict["files"].append(file)
        data_dict["durations"].append(duration) 

    # save to csv
    df = pd.DataFrame.from_dict(data_dict)
    df.to_csv(os.path.join( output_dir, "durations.csv" ),index=False)
    print("Done !")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="""Get durations of a collection of audios \n\n
                       Example run:
                            python get_durations.py
                                --input_dir /root/LJSpeech-1.1/
                                --output_dir /root/LJSpeech-1.1/
                                --n_jobs 24
                    """,
        formatter_class=RawTextHelpFormatter,
    )

    parser.add_argument(
        "--input_dir",
        type=str,
        default=None,
        required=True,
        help="Path of the folder containing the audio files to get durations",
    )

    parser.add_argument(
        "--output_dir",
        type=str,
        default=None,
        required=True,
        help="Path of the destination folder to store the csv with durations.",
    )

    parser.add_argument(
        "--n_jobs", type=int, default=None, help="Number of threads to use, by default it uses all cores"
    )

    args = parser.parse_args()

    process_files(input_dir=args.input_dir, output_dir=args.output_dir, file_ext="wav", n_jobs=args.n_jobs)