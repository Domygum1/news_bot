"""Interactive local setup for the War Thunder QQ news bot."""

import getpass
import json
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote
import warnings

import requests

from wt_news_bot import BotError, CONFIG, DEFAULT_MODEL, FETCH_TIMEOUT, OPENAI_API, QQClient, QQError


def read_settings(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        settings = json.loads(path.read_text(encoding="utf-8-sig"))
    except (UnicodeError, ValueError) as error:
        raise BotError("现有配置无法读取，请先修正文件格式") from error
    if not isinstance(settings, dict):
        raise BotError("现有配置必须是 JSON 对象")
    return settings


def read_value(settings: dict, field: str, label: str, *, secret: bool = False) -> str:
    existing = settings.get(field)
    existing = existing.strip() if isinstance(existing, str) else ""
    prompt = f"{label}（回车保留已有值）> " if existing else f"{label} > "
    while True:
        if secret:
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                value = getpass.getpass(prompt).strip()
        else:
            value = input(prompt).strip()
        if value or existing:
            return value or existing
        print(f"请填写 {label}。")


def collect_settings(original: dict, environment_key: str) -> dict:
    settings = original.copy()
    settings["qq_app_id"] = read_value(original, "qq_app_id", "QQ 机器人 AppID")
    settings["qq_client_secret"] = read_value(original, "qq_client_secret", "QQ 机器人 ClientSecret", secret=True)
    if environment_key:
        print("OpenAI API Key 将从当前环境变量 OPENAI_API_KEY 读取。")
    else:
        settings["openai_api_key"] = read_value(original, "openai_api_key", "OpenAI API Key", secret=True)
    model = settings.get("openai_model")
    settings["openai_model"] = model.strip() if isinstance(model, str) and model.strip() else DEFAULT_MODEL
    return settings


def write_settings(path: Path, settings: dict) -> None:
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, prefix=".env.setup.", delete=False) as draft:
        temporary = Path(draft.name)
        try:
            json.dump(settings, draft, ensure_ascii=False, indent=2)
            draft.write("\n")
        except BaseException:
            draft.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def check_credentials(settings: dict, environment_key: str) -> bool:
    qq_ok = False
    openai_ok = False
    with requests.Session() as session:
        try:
            gateway = QQClient(session, settings).request("GET", "/gateway").get("url")
            if gateway:
                qq_ok = True
                print("QQ 鉴权与网关查询通过。")
            else:
                print("QQ 未返回群事件网关，请检查开放平台配置。")
        except QQError as error:
            print(f"QQ 验证失败（HTTP {error.status}，错误码 {error.code}）。请检查机器人凭证和 IP 白名单。")
        except (BotError, requests.RequestException, ValueError):
            print("暂时无法验证 QQ，请检查配置和网络。")

        key = environment_key or settings["openai_api_key"]
        if not re.fullmatch(r"[!-~]+", key):
            print("OpenAI API Key 格式无效。")
            return False
        model = quote(settings["openai_model"], safe="")
        try:
            response = session.get(
                f"{OPENAI_API.rsplit('/', 1)[0]}/models/{model}",
                headers={"Authorization": f"Bearer {key}"},
                timeout=FETCH_TIMEOUT,
                allow_redirects=False,
            )
            if response.status_code == 200:
                openai_ok = True
                print("OpenAI 模型访问验证通过。")
            else:
                print(f"OpenAI 模型查询失败（HTTP {response.status_code}）。请检查 Key 和模型访问权限。")
        except requests.RequestException:
            print("暂时无法访问 OpenAI，请检查网络。")
    return qq_ok and openai_ok


def main() -> int:
    print("战争雷霆 QQ 新闻机器人 · 本地配置")
    print("QQ 开放平台 https://q.qq.com/")
    print("OpenAI API Key https://platform.openai.com/api-keys")
    try:
        original = read_settings(CONFIG)
        environment_key = os.environ.get("OPENAI_API_KEY", "").strip()
        settings = collect_settings(original, environment_key)
        if settings != original:
            write_settings(CONFIG, settings)
        print(f"本地配置已保存到 {CONFIG.name}。")
        print("正在验证 QQ 与 OpenAI 凭证。")
        if not check_credentials(settings, environment_key):
            print("配置已保存。修正后可重新运行 setup.bat。")
            return 1
    except (KeyboardInterrupt, EOFError, getpass.GetPassWarning):
        print("\n配置已退出。请在可交互的命令行窗口运行 setup.bat。")
        return 1
    except BotError as error:
        print(f"配置失败。{error}")
        return 1
    except OSError:
        print("无法读取或保存本地配置，请检查项目目录权限。")
        return 1
    print("配置完成。双击 start.bat 启动机器人。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
