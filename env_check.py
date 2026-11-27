"""1일차 환경 확인 노트북(day01_01_env_check.ipynb)의 확인 셀이 부르는 검사 코드입니다.

배우는 코드가 아니므로 읽거나 고치지 않아도 됩니다. 노트북의 셀은 이 파일의 함수를 한 줄로 부릅니다.
- Windows 와 Mac 에서 같은 방식으로 동작하고, 인터넷 연결 없이 동작합니다.
- 3.12 가 아닌 파이썬으로 실행돼도 한글 안내가 나오도록 오래된 파이썬에서도 되는 문법만 씁니다.
- 컴퓨터의 폴더 경로, 컴퓨터 이름, 이메일 전체는 출력하지 않습니다(개인정보).
"""

import inspect
import locale
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

# 기준 값: 가이드 문서가 설치하는 버전
PYTHON_VERSION = (3, 12)  # 가이드 "uv를 사용한 Python 패키지 관리"의 2절에서 설치하는 버전
NODE_MIN = 22  # 이 버전 이상이면 통과
NODE_RECOMMENDED = 26  # 가이드 "Node.js 26 LTS 설치"에서 설치하는 버전. 22 이상이면서 이 버전이 아니면 통과와 함께 권장을 알림

# "다시"가 나왔을 때 돌아갈 가이드 문서(제목과 절)
DOC_HUB = '"1일차 개발 환경 세팅"'
DOC_UV = '"uv를 사용한 Python 패키지 관리"'
DOC_NODE = '"Node.js 26 LTS 설치"'
DOC_GIT = '"Git 설치 및 설정"'
DOC_CODEX = '"Codex 확장 설치와 로그인"'
DOC_GITHUB = '"Git과 GitHub 첫 연습"'
DOC_KERNEL = DOC_UV + '의 6절 안 "Jupyter Notebook에서 사용"'

# 가이드 문서의 예시 값: 바꾸지 않고 그대로 붙여 넣었는지 알아보는 데 씁니다.
EXAMPLE_NAMES = ("Hong Gildong", "내 이름", "사용자이름")
EXAMPLE_EMAILS = ("you@example.com", "sesac@example.com", "숫자+사용자이름@users.noreply.github.com")
# commit 에 쓸 이메일: GitHub 가 만들어 주는 noreply 주소(공개 저장소에 실제 이메일이 보이지 않게)
NOREPLY_DOMAIN = "@users.noreply.github.com"
URL_PLACEHOLDERS = ("사용자이름", "내아이디", "저장소이름")

# E 묶음의 Codex 칸에 적을 수 있는 답
YES = ("예", "네", "응", "했음", "했습니다", "완료", "o", "y", "yes")
NO = ("아니요", "아니오", "아니", "안 함", "안함", "못 함", "못함", "x", "n", "no")

PASS = "통과"
AGAIN = "다시"
NOT_YET = "아직"

THIS_FOLDER = Path(__file__).resolve().parent
GITHUB_REPO = re.compile(r"^https://github\.com/[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?/[A-Za-z0-9._-]+$")


# ---------------------------------------------------------------- 노트북 셀이 부르는 함수


def check_python():
    """B 묶음: 파이썬 버전이 3.12 인지, 커널이 이 폴더의 .venv 인지 확인합니다."""
    _guard(lambda: _show(_python_rows()))


def check_tools():
    """C 묶음: uv, git, Node.js 의 버전을 읽어 표로 보여 줍니다."""
    _guard(lambda: _show(_tool_rows()))


def check_git_config():
    """D 묶음: git 의 global 사용자 이름과 이메일이 설정됐는지 확인합니다."""
    _guard(lambda: _show(_git_config_rows()))


def check_answers():
    """E 묶음: 학생이 적기 셀에 적은 두 값의 모양을 확인합니다."""
    names = _caller_names()
    _guard(lambda: _show(_answer_rows(names)))


def show_summary():
    """F 묶음: B~E 의 항목을 지금 다시 확인해 한 표로 보여 줍니다."""
    names = _caller_names()
    _guard(lambda: _show(_all_rows(names)))


def print_submission():
    """F 묶음: 제출 양식에 붙여 넣을 글 한 덩어리를 출력합니다."""
    names = _caller_names()
    _guard(lambda: _print_submission(_all_rows(names)))


# ---------------------------------------------------------------- 항목별 확인


def _python_rows():
    version = platform.python_version()
    if sys.version_info[:2] == PYTHON_VERSION:
        rows = [_row("파이썬 버전", version, PASS)]
    else:
        rows = [_row("파이썬 버전", version, AGAIN,
                     "먼저 커널이 이 폴더의 .venv 인지 봅니다. 방법은 %s에 있습니다. .venv 인데도 3.12 가 아니면 %s의 2절대로 3.12 를 설치합니다."
                     % (DOC_KERNEL, DOC_UV))]
    venv = THIS_FOLDER / ".venv"
    using_venv = sys.prefix != sys.base_prefix and Path(sys.prefix).resolve() == venv.resolve()
    if using_venv:
        rows.append(_row("노트북 커널", "이 폴더의 .venv", PASS))
    elif venv.exists():
        rows.append(_row("노트북 커널", "다른 파이썬", AGAIN,
                         "VS Code 오른쪽 위의 커널 이름을 눌러 이 폴더의 .venv 를 고른 뒤 이 셀을 다시 실행합니다. 방법은 %s에 있습니다."
                         % DOC_KERNEL))
    else:
        rows.append(_row("노트북 커널", ".venv 없음", AGAIN,
                         "터미널에서 이 폴더로 와 uv sync 를 한 뒤 커널로 .venv 를 고릅니다. uv sync 는 %s의 03절, 커널 고르기는 %s에 있습니다."
                         % (DOC_GITHUB, DOC_KERNEL)))
    return rows


def _tool_rows():
    rows = []
    tools = (("uv", ["uv", "--version"], DOC_UV + "의 1절", DOC_UV + '의 1절 안 "설치 확인"'),
             ("git", ["git", "--version"], DOC_GIT + "의 03절 방법 A(Windows)나 02절에서 뜨는 명령줄 도구 설치 창(Mac)", DOC_GIT + "의 05절(설치 확인)"),
             ("Node.js", ["node", "--version"], DOC_NODE + "의 03절", DOC_NODE + "의 04절(설치 확인)"))
    for name, command, install, check in tools:
        result = _run(command)
        if result is None:
            rows.append(_row(name, "찾지 못함", AGAIN,
                             "%s대로 설치합니다. 이미 설치했다면 VS Code 를 완전히 닫았다가 다시 연 뒤 이 셀을 실행합니다."
                             % install))
        elif result[0] != 0:
            todo = "터미널에서 %s을 따라 해 봅니다." % check
            if name == "git":
                todo += " Mac 에서는 터미널에 git --version 을 입력해 명령줄 도구 설치 창이 뜨면 설치를 끝내고 VS Code 를 다시 엽니다."
            rows.append(_row(name, "실행되지 않음", AGAIN, todo))
        else:
            version = _version(result[1])
            if name != "Node.js":
                rows.append(_row(name, version, PASS))
                continue
            major = _major(version)
            if major is None:
                rows.append(_row(name, version, AGAIN, "버전을 읽지 못했습니다. 터미널에서 %s을 따라 해 봅니다." % check))
            elif major < NODE_MIN:
                rows.append(_row(name, version, AGAIN,
                                 "v%d 이상이어야 합니다. %s대로 %d LTS 를 설치하고 VS Code 를 다시 엽니다. 그래도 같으면 현장조교에게 알립니다."
                                 % (NODE_MIN, install, NODE_RECOMMENDED)))
            elif major != NODE_RECOMMENDED:
                rows.append(_row(name, version, PASS,
                                 "%d LTS 를 권장하지만 이 버전 그대로 진행해도 됩니다." % NODE_RECOMMENDED))
            else:
                rows.append(_row(name, version, PASS))
    return rows


def _git_config_rows():
    result = _run(["git", "--version"])
    if result is None or result[0] != 0:
        todo = "git 이 준비되지 않아 확인할 수 없습니다. C 묶음의 git 줄부터 해결합니다. 설치는 %s에 있습니다." % DOC_GIT
        return [_row("git 사용자 이름", "확인 못 함", AGAIN, todo),
                _row("git 이메일", "확인 못 함", AGAIN, todo)]

    set_name = ("%s의 5단계대로 GitHub 사용자 이름을 넣어 %s의 06절 ①을 한 뒤 이 셀을 다시 실행합니다."
                % (DOC_HUB, DOC_GIT))
    set_email = ('%s의 5단계대로 GitHub Settings 의 Emails 에서 "Keep my email addresses private" 를 켜고, '
                 "거기 나오는 noreply 주소(%s 으로 끝남)를 넣어 %s의 06절 ①을 한 뒤 이 셀을 다시 실행합니다."
                 % (DOC_HUB, NOREPLY_DOMAIN, DOC_GIT))
    rows = []
    name = _git_value("user.name")
    if not name:
        rows.append(_row("git 사용자 이름", "설정 안 됨", AGAIN, set_name, "안 됨"))
    elif name in EXAMPLE_NAMES:
        rows.append(_row("git 사용자 이름", name, AGAIN, "문서의 예시가 그대로 들어갔습니다. " + set_name, "설정됨"))
    else:
        rows.append(_row("git 사용자 이름", name, PASS, "", "설정됨"))

    email = _git_value("user.email")
    if not email:
        rows.append(_row("git 이메일", "설정 안 됨", AGAIN, set_email, "안 됨"))
    elif email in EXAMPLE_EMAILS:
        rows.append(_row("git 이메일", _mask_email(email), AGAIN, "문서의 예시가 그대로 들어갔습니다. " + set_email, "설정됨"))
    elif not re.match(r"^[^@\s]+@[^@\s]+$", email):
        rows.append(_row("git 이메일", "이메일 모양이 아님", AGAIN, "@ 가 들어간 이메일이 아닙니다. " + set_email, "설정됨"))
    elif email.lower().endswith(NOREPLY_DOMAIN):
        rows.append(_row("git 이메일", _mask_email(email), PASS, "", "설정됨"))
    else:
        rows.append(_row("git 이메일", _mask_email(email), AGAIN,
                         "이 주소로 commit 하면 공개 저장소에 이메일이 그대로 보입니다. " + set_email, "noreply 아님"))
    return rows


def _answer_rows(names):
    rows = []
    if "codex_login" not in names:
        rows.append(_row("Codex 로그인", "적지 않음", NOT_YET, "E 묶음의 첫 번째 적기 셀을 먼저 실행합니다."))
    else:
        answer = _one_line(names["codex_login"])
        if answer == "":
            rows.append(_row("Codex 로그인", "비어 있음", AGAIN,
                             "따옴표 사이에 예 또는 아니요를 적고 그 적기 셀을 다시 실행합니다."))
        elif answer.lower() in YES:
            rows.append(_row("Codex 로그인", "예", PASS))
        elif answer.lower() in NO:
            rows.append(_row("Codex 로그인", "아니요", AGAIN,
                             "%s의 순서대로 로그인하고 첫 요청을 보낸 뒤, 칸을 예로 바꿔 그 적기 셀부터 다시 실행합니다." % DOC_CODEX))
        else:
            rows.append(_row("Codex 로그인", answer[:30], AGAIN, "예 또는 아니요 가운데 하나로 적습니다."))

    if "my_repo_url" not in names:
        rows.append(_row("GitHub 저장소 주소", "적지 않음", NOT_YET, "E 묶음의 두 번째 적기 셀을 먼저 실행합니다."))
    else:
        url = _clean_url(_one_line(names["my_repo_url"]))
        shape = "https://github.com/내아이디/저장소이름"
        if url == "":
            rows.append(_row("GitHub 저장소 주소", "비어 있음", AGAIN,
                             "%s의 05절에서 만든 내 저장소의 주소를 따옴표 사이에 붙여 넣고 그 적기 셀을 다시 실행합니다." % DOC_GITHUB))
        elif any(word in url for word in URL_PLACEHOLDERS):
            rows.append(_row("GitHub 저장소 주소", url[:80], AGAIN,
                             "예시의 자리 글자가 그대로 있습니다. 브라우저 주소창에서 내 저장소 주소를 복사해 넣습니다."))
        elif not GITHUB_REPO.match(url):
            rows.append(_row("GitHub 저장소 주소", url[:80], AGAIN,
                             "내 저장소 첫 화면의 주소를 그대로 붙여 넣습니다. 모양은 %s 이고, 저장소 만들기는 %s의 05절에 있습니다." % (shape, DOC_GITHUB)))
        else:
            rows.append(_row("GitHub 저장소 주소", url, PASS))
    return rows


def _all_rows(names):
    return _python_rows() + _tool_rows() + _git_config_rows() + _answer_rows(names)


# ---------------------------------------------------------------- 보여 주기


def _row(item, value, status, todo="", submit=None):
    return {"item": item, "value": value, "status": status, "todo": todo,
            "submit": value if submit is None else submit}


def _closing(rows):
    statuses = [row["status"] for row in rows]
    if NOT_YET in statuses:
        return "아직 실행하지 않은 셀이 있습니다. E 묶음의 적기 셀 두 개를 먼저 실행한 뒤 이 셀을 다시 실행합니다."
    if AGAIN in statuses:
        return "다시가 나온 줄은 '할 일'을 따라 한 뒤 이 셀을 다시 실행합니다."
    return "모두 통과입니다."


def _show(rows):
    """결과를 표로 보여 줍니다. 노트북에서는 표 모양으로, 터미널에서는 줄 글로 나옵니다."""
    table = ["| 항목 | 읽은 값 | 결과 | 할 일 |", "|---|---|---|---|"]
    lines = []
    for row in rows:
        status = row["status"] if row["status"] == PASS else "**%s**" % row["status"]
        table.append("| %s | %s | %s | %s |" % (_md(row["item"]), _md(row["value"]), status, _md(row["todo"])))
        lines.append(("%s: %s [%s] %s" % (row["item"], row["value"], row["status"], row["todo"])).rstrip())
    closing = _closing(rows)
    _display("\n".join(table + ["", closing]), "\n".join(lines + [closing]))


def _print_submission(rows):
    if any(row["status"] == NOT_YET for row in rows):
        print("아직 제출할 글을 만들 수 없습니다. E 묶음의 적기 셀 두 개를 먼저 실행한 뒤 이 셀을 다시 실행합니다.")
        return
    again = [row["item"] for row in rows if row["status"] == AGAIN]
    lines = ["===== 여기부터 복사 =====",
             "[1일차 환경 세팅 체크리스트]",
             "운영체제: " + _os_name()]
    lines += ["%s: %s (%s)" % (row["item"], row["submit"], row["status"]) for row in rows]
    lines += ["다시가 나온 항목: " + (", ".join(again) if again else "없음"),
              "===== 여기까지 복사 ====="]
    print("\n".join(lines))


def _display(markdown_text, plain_text):
    try:
        from IPython import get_ipython
        from IPython.display import display
        shell = get_ipython()
    except ImportError:
        shell = None
    if shell is None:
        print(plain_text)
    else:
        display({"text/markdown": markdown_text, "text/plain": plain_text}, raw=True)


def _guard(job):
    """확인 중에 생긴 문제를 영어 오류 화면 대신 한글 안내로 보여 줍니다."""
    try:
        job()
    except Exception as error:
        print("확인하는 중에 예상하지 못한 문제가 생겼습니다. 이 화면을 현장조교에게 보여 줍니다.")
        print("(문제 종류: %s)" % type(error).__name__)


# ---------------------------------------------------------------- 작은 도움 함수


def _run(command):
    """명령을 실행해 (종료 코드, 출력 글)을 돌려줍니다. 명령을 찾지 못하면 None 을 돌려줍니다."""
    path = shutil.which(command[0])  # Windows 에서는 uv.exe 처럼 .exe 가 붙은 파일도 찾습니다.
    if path is None:
        return None
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # Windows 에서 검은 창이 잠깐 뜨지 않게 합니다.
    try:
        done = subprocess.run([path] + command[1:], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=20, creationflags=flags)
    except (OSError, subprocess.SubprocessError):
        return (-1, "")
    return (done.returncode, _decode(done.stdout).strip())


def _decode(data):
    """명령의 출력을 글자로 바꿉니다. UTF-8 이 아니면(Windows 의 cp949 등) 컴퓨터의 기본 인코딩으로 읽습니다."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode(locale.getpreferredencoding(False), errors="replace")


def _version(text):
    found = re.search(r"v?\d+(?:\.\d+)+", text)
    if found:
        return found.group(0)
    return text.splitlines()[0][:40] if text else "알 수 없음"


def _major(version):
    """"v22.23.1" 같은 버전 글에서 앞의 큰 번호(22)를 읽습니다. 읽지 못하면 None 을 돌려줍니다."""
    found = re.match(r"v?(\d+)\.", version)
    return int(found.group(1)) if found else None


def _git_value(key):
    result = _run(["git", "config", "--global", "--get", key])
    if result is None or result[0] != 0:
        return ""
    return result[1]


def _mask_email(email):
    local, _, domain = email.partition("@")
    return local[:2] + "***@" + domain


def _one_line(value):
    return " ".join(str(value).split())


def _clean_url(text):
    url = text.strip()
    if url.endswith(".git"):
        url = url[:-4]
    url = url.rstrip("/")
    if url.startswith("http://"):
        url = "https://" + url[len("http://"):]
    if url.startswith("github.com/") or url.startswith("www.github.com/"):
        url = "https://" + url
    return url.replace("https://www.github.com/", "https://github.com/")


def _md(text):
    """표 칸 안의 글자가 표 모양을 깨지 않게 기호 앞에 역슬래시를 붙입니다."""
    return re.sub(r"([\\\x60*_\[\]<>|#])", r"\\\1", str(text))


def _caller_names():
    """이 함수를 부른 노트북 셀의 변수들(E 묶음에 적은 값)을 읽습니다."""
    try:
        return dict(inspect.currentframe().f_back.f_back.f_globals)
    except Exception:
        return {}


def _os_name():
    system = platform.system()
    if system == "Darwin":
        return "macOS " + (platform.mac_ver()[0] or "버전 알 수 없음")
    if system == "Windows":
        return _windows_name()
    return system + " " + platform.release()


def _windows_name():
    """Windows 의 버전과 빌드 번호를 읽습니다. Codex 확장의 Windows 요건을 현장조교가 바로 볼 수 있게 합니다."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
            build = str(winreg.QueryValueEx(key, "CurrentBuild")[0])
            revision = winreg.QueryValueEx(key, "UBR")[0]
            try:
                release = " " + str(winreg.QueryValueEx(key, "DisplayVersion")[0])
            except OSError:
                release = ""
        edition = "11" if int(build) >= 22000 else "10"
        return "Windows %s%s (빌드 %s.%s)" % (edition, release, build, revision)
    except Exception:
        return "Windows (빌드 %s)" % platform.version()
