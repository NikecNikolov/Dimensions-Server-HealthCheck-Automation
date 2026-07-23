"""File operations for renaming, replacing content, and creating ZIP files."""

import os
import subprocess
import time
import zipfile
from datetime import datetime
from typing import List, Tuple


def rename_mdd_mqd_files(directory: str, prefix: str = "TestEvent") -> List[Tuple[str, str]]:
    """Rename .mdd/.mqd files using the provided prefix.
    
    WARNING: This implementation will overwrite existing target files.
    
    Args:
        directory: Directory containing the files
        prefix: Complete name for the new filename (e.g., "TestEvent200126" or "MyProject")
                If prefix is "TestEvent", date will be added automatically.
    
    Returns:
        List of tuples (old_path, new_path) for renamed files
    """
    mappings: List[Tuple[str, str]] = []

    files = [f for f in os.listdir(directory) if f.lower().endswith(('.mdd', '.mqd'))]
    for fname in files:
        base, ext = os.path.splitext(fname)
        # Use the prefix as-is (user has already added date if they wanted it)
        new_base = prefix
        # Use a strict target name (no automatic _N suffix). If a file with
        # the desired target already exists, replace it.
        new_name = f"{new_base}{ext}"
        oldp = os.path.join(directory, fname)
        newp = os.path.join(directory, new_name)
        try:
            # os.replace will overwrite the destination if it exists
            os.replace(oldp, newp)
        except Exception:
            # Fallback to os.rename if replace is not available for some reason
            os.rename(oldp, newp)
        mappings.append((oldp, newp))
    return mappings


def _find_notepadpp_executable() -> str:
    """Find Notepad++ executable path.
    
    Returns:
        Path to notepad++.exe or empty string if not found
    """
    candidates = [
        r"C:\Program Files\Notepad++\notepad++.exe",
        r"C:\Program Files (x86)\Notepad++\notepad++.exe",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return ""


def _open_and_close_notepadpp(fpath: str, wait_sec: float = 1.0) -> None:
    """Open a file in Notepad++ (if present), wait briefly, then close the process.

    We open the editor only for visual verification; the file is already written
    by the replacer. This helper attempts a graceful terminate and falls back
    to kill if needed.
    
    Args:
        fpath: Path to file to open
        wait_sec: Seconds to wait before closing
    """
    npp = _find_notepadpp_executable()
    if not npp:
        return
    try:
        proc = subprocess.Popen([npp, fpath])
        time.sleep(wait_sec)
        try:
            proc.terminate()
            proc.wait(timeout=2)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass
    except Exception:
        # Best-effort; don't fail the whole flow if Notepad++ can't be launched
        return


def replace_old_with_new_in_mqd(directory: str, mappings: List[Tuple[str, str]], 
                                  open_in_notepadpp: bool = True) -> List[Tuple[str, str]]:
    """Update .mqd contents by replacing old base names with new base names.
    
    Args:
        directory: Directory containing .mqd files
        mappings: List of (old_path, new_path) tuples from rename operation
        open_in_notepadpp: Whether to open files in Notepad++ for verification
    
    Returns:
        List of tuples (file_path, status) indicating results
    """
    results: List[Tuple[str, str]] = []
    repl = {}
    for oldp, newp in mappings:
        oldbase = os.path.splitext(os.path.basename(oldp))[0]
        newbase = os.path.splitext(os.path.basename(newp))[0]
        repl[oldbase] = newbase

    # Pre-resolve Notepad++ once (if requested) to avoid repeated lookups
    npp_available = False
    if open_in_notepadpp:
        npp_available = bool(_find_notepadpp_executable())

    for fname in os.listdir(directory):
        if not fname.lower().endswith('.mqd'):
            continue
        fpath = os.path.join(directory, fname)
        try:
            with open(fpath, 'r', encoding='utf-8', errors='ignore') as fh:
                txt = fh.read()
            newtxt = txt
            for oldb, newb in repl.items():
                newtxt = newtxt.replace(oldb, newb)
            if newtxt != txt:
                # Write changes to disk first
                with open(fpath, 'w', encoding='utf-8') as fh:
                    fh.write(newtxt)
                results.append((fpath, 'updated'))
                # Optionally show the file briefly in Notepad++ then close it
                if open_in_notepadpp and npp_available:
                    _open_and_close_notepadpp(fpath, wait_sec=1.0)
            else:
                results.append((fpath, 'no-change'))
        except Exception as e:
            results.append((fpath, f'error: {e}'))
    return results


def run_full(prefix: str = "TestEvent", open_in_notepadpp: bool = True, script_dir: str = None) -> Tuple[List[Tuple[str, str]], List[Tuple[str, str]]]:
    """High-level helper: run rename + replace in the WorkFiles directory.
    
    Args:
        prefix: Prefix for renamed files
        open_in_notepadpp: Whether to open files in Notepad++ for verification
        script_dir: Base directory (if None, uses __file__ location)
    
    Returns:
        Tuple of (mappings, replace_results)
    """
    if script_dir is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
    workfiles_dir = os.path.join(script_dir, "WorkFiles")
    mappings = rename_mdd_mqd_files(workfiles_dir, prefix=prefix)
    replace_results = replace_old_with_new_in_mqd(workfiles_dir, mappings, open_in_notepadpp=open_in_notepadpp)
    return mappings, replace_results


def create_zip_for_upload(mdd_mqd_directory: str, base_name: str, zip_output_directory: str) -> str | None:
    """Create a zip file containing the MDD and MQD/DDF files.
    
    Args:
        mdd_mqd_directory: folder where the MDD/MQD files are located
        base_name: base name (without extension) e.g. "TestEvent130126"
        zip_output_directory: folder where the zip file should be created
    
    Returns:
        Full path to the created zip file, or None if creation failed.
    
    The function looks for files:
      - {base_name}.mdd in mdd_mqd_directory
      - {base_name}.mqd (or .ddf if .mqd not found) in mdd_mqd_directory
    
    Creates: {base_name}.zip in zip_output_directory.
    Deletes any existing .zip files in zip_output_directory before creating the new one.
    """
    try:
        mdd_file = os.path.join(mdd_mqd_directory, f"{base_name}.mdd")
        # Try .mqd first, then fall back to .ddf
        mqd_file = os.path.join(mdd_mqd_directory, f"{base_name}.mqd")

        
        # Check both files exist
        if not os.path.exists(mdd_file):
            print(f"create_zip_for_upload: MDD file not found: {mdd_file}")
            return None
        if not os.path.exists(mqd_file):
            print(f"create_zip_for_upload: MQD file not found: {mqd_file}")
            return None
        
        # Create zip output directory if it doesn't exist
        os.makedirs(zip_output_directory, exist_ok=True)
        
        # Delete any existing .zip files in the zip output directory
        for file in os.listdir(zip_output_directory):
            if file.lower().endswith('.zip'):
                old_zip_path = os.path.join(zip_output_directory, file)
                try:
                    os.remove(old_zip_path)
                    print(f"create_zip_for_upload: deleted old zip file: {old_zip_path}")
                except Exception as e:
                    print(f"create_zip_for_upload: warning - could not delete old zip: {e}")
        
        # Create the zip file in the output directory
        zip_path = os.path.join(zip_output_directory, f"{base_name}.zip")
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.write(mdd_file, arcname=os.path.basename(mdd_file))
            zf.write(mqd_file, arcname=os.path.basename(mqd_file))
        
        print(f"create_zip_for_upload: created {zip_path}")
        return zip_path
    except Exception as e:
        print(f"create_zip_for_upload: error creating zip: {e}")
        return None


def check_required_files(workfiles_dir: str, sample_file_name: str = "TestSample_UPLOAD.txt") -> None:
    """Check if required files exist in the WorkFiles folder.
    
    Args:
        workfiles_dir: Path to WorkFiles directory
        sample_file_name: Name of the sample file to check for
    """
    print("Checking for required files in WorkFiles folder...")
    
    # Check for .mdd files
    mdd_files = [f for f in os.listdir(workfiles_dir) if f.lower().endswith('.mdd')] if os.path.exists(workfiles_dir) else []
    if mdd_files:
        print(f"✅ Found {len(mdd_files)} .mdd file(s): {', '.join(mdd_files)}")
    else:
        print(f"❌ ERROR: No .mdd files found in {workfiles_dir}")
    
    # Check for .mqd files
    mqd_files = [f for f in os.listdir(workfiles_dir) if f.lower().endswith('.mqd')] if os.path.exists(workfiles_dir) else []
    if mqd_files:
        print(f"✅ Found {len(mqd_files)} .mqd file(s): {', '.join(mqd_files)}")
    else:
        print(f"❌ ERROR: No .mqd files found in {workfiles_dir}")
    
    # Check for sample file
    sample_file = os.path.join(workfiles_dir, sample_file_name)
    if os.path.exists(sample_file):
        print(f"✅ Found sample file: {sample_file_name}")
    else:
        print(f"❌ ERROR: Sample file not found: {sample_file_name}")
    
    print(f"{'='*60}\n")
