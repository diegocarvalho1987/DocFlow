"""
Move inconsistent/invalid documents to a common folder
This module handles moving files from inconsistency folders to a public input folder
"""
import os
import shutil
from ..utils.logger import get_logger


def mover_inconsistencias(origem_dirs=None, destino=None, log=None):
    """
    Move files from inconsistency folders to the general input folder.
    
    Args:
        origem_dirs: List of source folders. If None, uses default values.
        destino: Destination folder. If None, uses default folder.
        log: Optional logging function. If not provided, uses default logger.
    
    Returns:
        dict: {"total_movidos": int, "total_erros": int}
    """
    if origem_dirs is None:
        # Default: use user's Documents folder
        base_dir = os.path.join(os.path.expanduser('~'), 'Documents', 'DocFlow')
        origem_dirs = [
            os.path.join(base_dir, 'CompanyA_Inconsistencies'),
            os.path.join(base_dir, 'CompanyB_Inconsistencies')
        ]
    if destino is None:
        destino = os.path.join(os.path.expanduser('~'), 'Documents', 'DocFlow', 'General')
    
    logger = get_logger(__name__)
    if not log:
        log = logger.info
    
    total_movidos = 0
    total_erros = 0
    
    # Validate destination folder
    if not os.path.exists(destino):
        log(f"[ERROR] Destination folder does not exist: {destino}")
        log("[WARNING] Attempting to create destination folder...")
        try:
            os.makedirs(destino, exist_ok=True)
            log(f"[INFO] Destination folder created: {destino}")
        except Exception as e:
            log(f"[ERROR] Failed to create destination folder: {e}")
            return {"total_movidos": 0, "total_erros": len(origem_dirs)}
    
    # Process each source folder
    for origem in origem_dirs:
        if not os.path.exists(origem):
            log(f"[INFO] Source folder does not exist: {origem}")
            continue
        
        try:
            arquivos = os.listdir(origem)
        except Exception as e:
            log(f"[ERROR] Failed to list files in {origem}: {e}")
            total_erros += 1
            continue
        
        if not arquivos:
            log(f"[INFO] No files to move in: {origem}")
            continue
        
        log(f"[INFO] Processing {len(arquivos)} file(s) from {os.path.basename(origem)}")
        
        for arquivo in arquivos:
            origem_path = os.path.join(origem, arquivo)
            destino_path = os.path.join(destino, arquivo)
            
            # Check if destination file already exists
            if os.path.exists(destino_path):
                # Add numeric suffix to avoid overwrite
                base, ext = os.path.splitext(arquivo)
                n = 1
                while os.path.exists(destino_path):
                    novo_nome = f"{base}_({n}){ext}"
                    destino_path = os.path.join(destino, novo_nome)
                    n += 1
                log(f"[WARNING] File already exists in destination, renaming to: {os.path.basename(destino_path)}")
            
            try:
                shutil.move(origem_path, destino_path)
                total_movidos += 1
                log(f"[INFO] Inconsistency moved: {arquivo} → {os.path.basename(destino)}")
            except Exception as e:
                total_erros += 1
                log(f"[ERROR] Failed to move {arquivo}: {e}")
    
    if total_movidos > 0:
        log(f"[INFO] Inconsistency file movement completed: {total_movidos} file(s) moved")
    else:
        log("[INFO] Inconsistency file movement completed: no files to move")
    
    if total_erros > 0:
        log(f"[WARNING] {total_erros} error(s) during movement")
    
    return {"total_movidos": total_movidos, "total_erros": total_erros}

