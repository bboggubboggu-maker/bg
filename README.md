# OSM Nominatim 거리측정 PyQt5 앱

간단한 PyQt5 GUI 앱으로, OpenStreetMap의 Nominatim API로 출발지/도착지를 조회하고 두 좌표 사이의 직선 거리를 계산합니다.

설치 (가상환경 없이 전역으로 설치):

Windows에서 전역 설치 예시:

```powershell
# 1) Python이 설치되어 있지 않다면 https://www.python.org/downloads/windows/ 에서 설치
# 2) 설치 후 PowerShell을 열어 아래 명령 실행
pip install --upgrade pip
pip install PyQt5 requests
```

또는 `requirements.txt`로 한 번에 설치:

```powershell
pip install -r requirements.txt
```

실행:

```powershell
python distance_app.py
```

VS Code에서 `Import "requests" could not be resolved` 또는 `Import "PyQt5" could not be resolved` 경고가 보이면, 사용하는 Python 인터프리터에 해당 패키지가 설치되어 있지 않기 때문입니다. 오른쪽 아래의 Python 버전 표시를 클릭하여 올바른 인터프리터를 선택하거나, 위의 `pip install`로 패키지를 설치하세요.

사용법:
- `출발지`와 `도착지`에 장소 이름(예: 서울역, Incheon International Airport 등)을 입력합니다.
- `조회 및 계산`을 누르면 Nominatim으로 조회하여 유효한 장소인지 확인합니다.
- 조회 성공 시 총거리가 km 단위로 표시되고 `지도에서 보기` 버튼을 눌러 웹브라우저의 OSM 방향(directions) 페이지를 엽니다.

주의:
- Nominatim을 사용할 때는 적절한 `User-Agent`를 설정해야 합니다. 현재 스크립트에 포함된 연락처 주소를 필요에 따라 변경하세요.
- 이 앱은 직선(haversine) 거리를 계산합니다. 실제 도로 주행 거리가 필요하면 라우팅 API를 사용해야 합니다.
