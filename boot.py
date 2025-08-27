from utils import Utils
import storage

if not Utils.file_exists("keep-readonly"):
    storage.remount("/", readonly=False)