# pywb

Nový věk zpřístupnění českého webového archivu.

## Odkazy

[Zpřístupnění sklizní z roku 2023 kurátorům pomocí pywb](https://github.com/orgs/WebarchivCZ/projects/2)
[Webarchiv.cz dokumentace Pywb](https://webarchivcz.github.io/pywb/)

## Lokální vývoj

Pro lokální nasazení potřebujete Ansible, Python 3 s modulem `venv`, Docker
a příkaz `docker-compose`.

1. Do `./local-collection/index/` uložte indexy sklizně a do
   `./local-collection/Topics-2023-07-T-APVVM/` její archivní soubory.
   Cesty k datům můžete upravit v `ci/group_vars/local/collection.yaml`.
2. Z kořene repozitáře spusťte `./local-pywb.sh`. Ansible vytvoří konfiguraci
   `./local-pywb/docker-compose-local.yaml` a obslužné skripty.
3. Spusťte `./local-pywb/run.sh` a otevřete
   [http://127.0.0.1:8080/](http://127.0.0.1:8080/).
4. Pro zastavení použijte `./local-pywb/stop.sh`.

## Překlady rozhraní

České překlady se upravují v `i18n/translations/cs/LC_MESSAGES/messages.po`.
Anglické texty se přebírají ze šablon. Následující příkazy spusťte z kořene
repozitáře v PowerShellu s Pythonem 3.9+:

```powershell
python -m venv .venv-i18n
$python = '.\.venv-i18n\Scripts\python.exe'
& $python -m pip install -r i18n/requirements.txt
& $python -m pip download --only-binary=:all: --no-deps --dest .venv-i18n pywb==2.11.1
$wheel = Get-Item .venv-i18n/pywb-2.11.1-*.whl
& $python i18n/catalog.py update $wheel.FullName
# Doplňte nové překlady v souboru messages.po.
& $python i18n/catalog.py compile
```

V Linuxu spusťte odpovídající příkazy z kořene repozitáře v Bashi:

```bash
python3 -m venv .venv-i18n
source .venv-i18n/bin/activate
python -m pip install -r i18n/requirements.txt
python -m pip download --only-binary=:all: --no-deps --dest .venv-i18n pywb==2.11.1
python i18n/catalog.py update .venv-i18n/pywb-2.11.1-*.whl
# Doplňte nové překlady v souboru messages.po.
python i18n/catalog.py compile
```

Příkaz `update` načte vlastní šablony a doplní zděděné šablony ze zadané verze
pywb. Při změně produkční verze aktualizujte také verzi balíčku v tomto postupu
a ve workflow `catalogs.yml`. Po samotné úpravě překladu stačí spustit
`compile`. Výstupem jsou soubory `messages.mo` v adresářích
`i18n/translations/{cs,en}/LC_MESSAGES/`. GitHub Actions sestaví katalogy
a uloží je jako artefakt `pywb-translations`.
