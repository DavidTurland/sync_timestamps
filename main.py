import os
import stat
import paramiko

REMOTE_HOST = "remote_host"
REMOTE_USER = "username"
REMOTE_PATH = "/remote/directory"
LOCAL_PATH = "/local/directory"
SSH_KEY = "/path/to/private/key"  # or None if using password

def collect_remote_timestamps(host, user, remote_path, ssh_key=None, password=None):
    timestamps = {}

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    if ssh_key:
        ssh.connect(host, username=user, key_filename=ssh_key)
    else:
        ssh.connect(host, username=user, password=password)

    sftp = ssh.open_sftp()

    def walk(remote_dir, local_dir):
        for entry in sftp.listdir_attr(remote_dir):
            remote_item = os.path.join(remote_dir, entry.filename)
            local_item = os.path.join(local_dir, entry.filename)

            if stat.S_ISDIR(entry.st_mode):
                walk(remote_item, local_item)
            else:
                # Save timestamps (atime, mtime, size)
                timestamps[local_item] = (entry.st_atime, entry.st_mtime,entry.st_size)

    walk(remote_path, LOCAL_PATH)

    sftp.close()
    ssh.close()
    return timestamps


def apply_local_timestamps(timestamps):
    for local_file, (atime, mtime, size) in timestamps.items():
        if os.path.exists(local_file):
            os.utime(local_file, (atime, mtime))
            print(f"Updated: {local_file}")
        else:
            print(f"Skipped (missing locally): {local_file}")


if __name__ == "__main__":
    # Collect timestamps from remote
    ts = collect_remote_timestamps(
        REMOTE_HOST,
        REMOTE_USER,
        REMOTE_PATH,
        ssh_key=SSH_KEY
    )

    # Apply timestamps locally
    apply_local_timestamps(ts)
