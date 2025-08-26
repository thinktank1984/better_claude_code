#!/usr/bin/env python3
"""
File to JSON Key-Value Converter Utility
Converts files to JSON format and back, with path preservation and copying capabilities.
"""

import json
import os
import shutil
import time
from pathlib import Path
from typing import Dict, List, Any
import base64
import mimetypes

def file_to_json_kv(file_path: str) -> Dict[str, Any]:
    """
    Convert a single file to JSON key-value format.
    
    Args:
        file_path: Path to the file to convert
        
    Returns:
        Dictionary with file metadata and content
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Get file stats
    stat = file_path.stat()
    
    # Determine if file is binary or text
    mime_type, _ = mimetypes.guess_type(str(file_path))
    is_binary = mime_type and not mime_type.startswith('text/')
    
    # Read file content
    if is_binary:
        with open(file_path, 'rb') as f:
            content = base64.b64encode(f.read()).decode('utf-8')
        encoding = 'base64'
    else:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            encoding = 'utf-8'
        except UnicodeDecodeError:
            # Fallback to binary if text reading fails
            with open(file_path, 'rb') as f:
                content = base64.b64encode(f.read()).decode('utf-8')
            encoding = 'base64'
    
    return {
        "path": str(file_path.absolute()),
        "name": file_path.name,
        "size": stat.st_size,
        "modified": stat.st_mtime,
        "permissions": oct(stat.st_mode)[-3:],
        "mime_type": mime_type,
        "encoding": encoding,
        "content": content,
        "is_binary": encoding == 'base64'
    }

def files_to_json_collection(file_paths: List[str], output_path: str = None) -> Dict[str, Any]:
    """
    Convert multiple files to a JSON collection.
    
    Args:
        file_paths: List of file paths to convert
        output_path: Optional path to save the JSON collection
        
    Returns:
        Dictionary containing all files and metadata
    """
    collection = {
        "metadata": {
            "total_files": len(file_paths),
            "created_at": time.time(),
            "version": "1.0"
        },
        "files": {}
    }
    
    for file_path in file_paths:
        try:
            file_data = file_to_json_kv(file_path)
            # Use relative path as key for easier handling
            key = str(Path(file_path).name)
            counter = 1
            original_key = key
            
            # Handle duplicate filenames
            while key in collection["files"]:
                name, ext = os.path.splitext(original_key)
                key = f"{name}_{counter}{ext}"
                counter += 1
            
            collection["files"][key] = file_data
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            collection["files"][f"ERROR_{Path(file_path).name}"] = {
                "error": str(e),
                "original_path": file_path
            }
    
    # Save to file if output path specified
    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(collection, f, indent=2, ensure_ascii=False)
        print(f"Collection saved to: {output_path}")
    
    return collection

def json_kv_to_file(file_data: Dict[str, Any], target_path: str = None) -> str:
    """
    Convert JSON key-value data back to a file.
    
    Args:
        file_data: Dictionary with file data from file_to_json_kv
        target_path: Optional target path, uses original path if not specified
        
    Returns:
        Path where file was created
    """
    if "error" in file_data:
        raise ValueError(f"Cannot restore file with error: {file_data['error']}")
    
    # Determine target path
    if target_path is None:
        target_path = file_data["path"]
    
    target_path = Path(target_path)
    
    # Create parent directories if they don't exist
    target_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Write file content
    if file_data["encoding"] == "base64":
        content = base64.b64decode(file_data["content"])
        with open(target_path, 'wb') as f:
            f.write(content)
    else:
        with open(target_path, 'w', encoding='utf-8') as f:
            f.write(file_data["content"])
    
    # Restore file permissions if possible
    try:
        os.chmod(target_path, int(file_data["permissions"], 8))
    except (KeyError, ValueError, OSError):
        pass  # Skip if permissions can't be restored
    
    # Restore modification time if possible
    try:
        os.utime(target_path, (file_data["modified"], file_data["modified"]))
    except (KeyError, OSError):
        pass  # Skip if time can't be restored
    
    return str(target_path)

def restore_files_from_json(json_path: str, target_dir: str = None) -> List[str]:
    """
    Restore all files from a JSON collection.
    
    Args:
        json_path: Path to the JSON collection file
        target_dir: Optional target directory, uses original paths if not specified
        
    Returns:
        List of restored file paths
    """
    with open(json_path, 'r', encoding='utf-8') as f:
        collection = json.load(f)
    
    restored_files = []
    
    for filename, file_data in collection["files"].items():
        try:
            if target_dir:
                # Restore to target directory with original filename
                target_path = Path(target_dir) / file_data["name"]
            else:
                # Restore to original path
                target_path = None
            
            restored_path = json_kv_to_file(file_data, str(target_path) if target_path else None)
            restored_files.append(restored_path)
            print(f"Restored: {restored_path}")
            
        except Exception as e:
            print(f"Error restoring {filename}: {e}")
    
    return restored_files

def copy_files_to_path(file_paths: List[str], target_dir: str, preserve_structure: bool = False) -> List[str]:
    """
    Copy files to a target directory.
    
    Args:
        file_paths: List of source file paths
        target_dir: Target directory path
        preserve_structure: Whether to preserve directory structure
        
    Returns:
        List of copied file paths
    """
    target_dir = Path(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    
    copied_files = []
    
    for file_path in file_paths:
        source = Path(file_path)
        
        if not source.exists():
            print(f"Source file not found: {source}")
            continue
        
        if preserve_structure:
            # Preserve relative directory structure
            relative_path = source.relative_to(source.anchor) if source.is_absolute() else source
            target_path = target_dir / relative_path
            target_path.parent.mkdir(parents=True, exist_ok=True)
        else:
            # Flat copy to target directory
            target_path = target_dir / source.name
        
        try:
            shutil.copy2(source, target_path)
            copied_files.append(str(target_path))
            print(f"Copied: {source} -> {target_path}")
        except Exception as e:
            print(f"Error copying {source}: {e}")
    
    return copied_files

# CLI interface
def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="File to JSON converter utility")
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Convert to JSON
    to_json = subparsers.add_parser('to-json', help='Convert files to JSON')
    to_json.add_argument('files', nargs='+', help='Files to convert')
    to_json.add_argument('-o', '--output', required=True, help='Output JSON file')
    
    # Restore from JSON
    from_json = subparsers.add_parser('from-json', help='Restore files from JSON')
    from_json.add_argument('json_file', help='JSON file to restore from')
    from_json.add_argument('-d', '--target-dir', help='Target directory (optional)')
    
    # Copy files
    copy_cmd = subparsers.add_parser('copy', help='Copy files to directory')
    copy_cmd.add_argument('files', nargs='+', help='Files to copy')
    copy_cmd.add_argument('-d', '--target-dir', required=True, help='Target directory')
    copy_cmd.add_argument('--preserve-structure', action='store_true', help='Preserve directory structure')
    
    args = parser.parse_args()
    
    if args.command == 'to-json':
        files_to_json_collection(args.files, args.output)
    elif args.command == 'from-json':
        restore_files_from_json(args.json_file, args.target_dir)
    elif args.command == 'copy':
        copy_files_to_path(args.files, args.target_dir, args.preserve_structure)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()