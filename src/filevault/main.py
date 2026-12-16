from filevault.crypto.aes import AESGCM
from filevault.file_manager import read_file, write_file
from filevault.cli import parse_args
from pathlib import Path
import logging


def main() -> int:
    """
    main
    """

    aes = AESGCM()
    setup_logger()
    args = parse_args()
    input_file = Path(args.file)

    if not input_file.exists():
        logging.error(f"Input file does not exist: {input_file}")
        return 1
    
    output_path = get_output_path(args, input_file)

    if output_path.resolve() == input_file.resolve():
        logging.error(f"Refusing to overwrite the input file in place. Use a different output path than {output_path}")
        return 1
    
    if output_path.exists():
        logging.warning(f"Output file already exists and will be overwritten: {output_path}")

    if args.command == "encrypt":
        try:
            data = read_file(input_file)
            logging.info(f"Encrypting {input_file} file and writing as {output_path}")
            encrypted = aes.encrypt(data, args.password)
            write_file(output_path, encrypted)
            logging.info("Encryption completed successfully")
        except Exception:
            logging.exception("Encryption failed")
            return 1


    elif args.command == "decrypt":
        try:            
            data = read_file(input_file)

            logging.info(f"Decrypting {input_file} and writing as {output_path}")
            decrypted = aes.decrypt(data, args.password)

            write_file(output_path, decrypted)

            logging.info("Decryption completed successfully")
            
        except ValueError:
            logging.exception("Decryption failed")
            return 1 
    
    return 0


def setup_logger() -> None:
    """
    Configure logging to ~/.filevault/logs/app.log and console, avoiding duplicate handlers
    """

    if logging.getLogger().hasHandlers():
        return

    log_dir = Path.home() / ".filevault" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "app.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

def get_output_path(args, input_file: Path) -> Path:
    """
    returns working output_path
    """

    if args.output:
        return Path(args.output)
    
    if args.command == "encrypt":
        return input_file.with_suffix(input_file.suffix + ".enc")

    if args.command == "decrypt":
        if input_file.suffix == ".enc":
            return input_file.with_suffix("")
        else:
            return Path(str(input_file) + ".dec")



if __name__ == "__main__":
    import sys
    sys.exit(main())
