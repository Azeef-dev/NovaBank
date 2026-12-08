import subprocess
from dataclasses import dataclass

from app.config import COBOL_EXE, DATA_DIR


class BridgeError(Exception):
    pass


@dataclass(frozen=True)
class Account:
    number: str
    name: str
    balance: float


@dataclass(frozen=True)
class Transaction:
    date: str
    kind: str
    amount: float
    balance: float
    note: str


class CobolBridge:
    def __init__(self):
        if not COBOL_EXE.exists():
            raise FileNotFoundError(
                "COBOL program not found:\n"
                f"{COBOL_EXE}\n\n"
                "Please run build_cobol.bat (Windows) or build_cobol.sh first."
            )
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    def _call(self, *parts):
        values = [str(part) for part in parts]
        for value in values:
            if "|" in value or "\n" in value or "\r" in value:
                raise BridgeError("Input contains an invalid character")

        payload = ("|".join(values) + "\n").encode("utf-8")
        try:
            result = subprocess.run(
                [str(COBOL_EXE)],
                input=payload,
                capture_output=True,
                cwd=str(DATA_DIR),
                timeout=15,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except subprocess.TimeoutExpired:
            raise BridgeError("COBOL core did not respond in time")
        except OSError as exc:
            raise BridgeError(f"Could not start COBOL core: {exc}")

        text = result.stdout.decode("utf-8", errors="replace")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if not lines:
            error_text = result.stderr.decode("utf-8", errors="replace").strip()
            raise BridgeError(error_text or "No response from COBOL core")
        return lines

    def _execute(self, *parts):
        lines = self._call(*parts)
        for line in reversed(lines):
            if line.startswith("ERR|"):
                raise BridgeError(line[4:])
            if line.startswith("OK|"):
                return line[3:], lines
        raise BridgeError("Unexpected response from COBOL core")

    def create_account(self, name, pin, opening_amount):
        payload, _ = self._execute("CREATE", name, pin, f"{opening_amount:.2f}")
        return payload

    def login(self, account_no, pin):
        payload, _ = self._execute("LOGIN", account_no, pin)
        number, name, balance = payload.split("|", 2)
        return Account(number=number, name=name, balance=float(balance))

    def deposit(self, account_no, pin, amount):
        payload, _ = self._execute("DEPOSIT", account_no, pin, f"{amount:.2f}")
        return float(payload)

    def withdraw(self, account_no, pin, amount):
        payload, _ = self._execute("WITHDRAW", account_no, pin, f"{amount:.2f}")
        return float(payload)

    def transfer(self, account_no, pin, to_account, amount):
        payload, _ = self._execute("TRANSFER", account_no, pin, to_account, f"{amount:.2f}")
        return float(payload)

    def history(self, account_no, pin):
        _, lines = self._execute("HISTORY", account_no, pin)
        items = []
        for line in lines:
            if not line.startswith("TX|"):
                continue
            parts = line.split("|")
            if len(parts) < 6:
                continue
            note = parts[6].strip() if len(parts) > 6 else ""
            items.append(
                Transaction(
                    date=parts[2].strip(),
                    kind=parts[3].strip(),
                    amount=float(parts[4]),
                    balance=float(parts[5]),
                    note=note,
                )
            )
        items.reverse()
        return items