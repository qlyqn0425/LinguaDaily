
"""
LinguaDaily
JSON Safety Utilities
Version: V01
STEP 32.4 - Data Integrity

功能：
1. JSON 安全寫入。
2. 建立獨立暫存檔。
3. 保留 Unicode 文字。
4. 寫入成功後替換正式檔案。
5. 發生異常時清除暫存檔。
"""

import json
import os
import tempfile

from pathlib import Path


def atomic_write_json(file_path, data):
    """
    安全寫入 JSON 資料。

    成功時回傳 True。
    失敗時保留原始檔案並引發例外，
    由呼叫端決定如何處理。
    """

    path = Path(file_path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.stem}_",
            suffix=".tmp",
            delete=False
        ) as file:

            temp_path = Path(file.name)

            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4,
                allow_nan=False
            )

            file.flush()

            os.fsync(file.fileno())

        os.replace(temp_path, path)

        return True

    finally:

        if temp_path is not None:

            try:

                temp_path.unlink(
                    missing_ok=True
                )

            except OSError:

                pass
