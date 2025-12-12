import sys
import math
import webbrowser

# Check required dependencies and provide clear instructions if missing
missing = []
try:
    import requests
except Exception:
    requests = None
    missing.append('requests')

try:
    from PyQt5 import QtWidgets, QtCore
except Exception:
    QtWidgets = None
    QtCore = None
    missing.append('PyQt5')

if missing:
    msg = (
        'Missing Python dependencies: ' + ', '.join(missing) + '\n\n'
        'Install Python (3.8+) and then install packages globally (no venv) using:\n'
        '    pip install --upgrade pip\n'
        '    pip install PyQt5 requests\n\n'
        'After installing, re-run: python distance_app.py\n\n'
        'If Python is not recognized, add it to your PATH or install from https://www.python.org/downloads/windows/'
    )
    try:
        # If PyQt5 partially available, show a message box; otherwise print to console
        if QtWidgets is not None:
            app = QtWidgets.QApplication(sys.argv)
            QtWidgets.QMessageBox.critical(None, '의존성 누락', msg)
        else:
            print(msg)
    except Exception:
        print(msg)
    sys.exit(1)


def haversine(lat1, lon1, lat2, lon2):
    # Radius of Earth in kilometers
    R = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c


class DistanceApp(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('OSM Nominatim 거리측정')
        self.setMinimumSize(520, 240)

        layout = QtWidgets.QVBoxLayout()

        form = QtWidgets.QFormLayout()
        self.origin_edit = QtWidgets.QLineEdit()
        self.dest_edit = QtWidgets.QLineEdit()
        form.addRow('출발지:', self.origin_edit)
        form.addRow('도착지:', self.dest_edit)

        layout.addLayout(form)

        btn_layout = QtWidgets.QHBoxLayout()
        self.calc_btn = QtWidgets.QPushButton('조회 및 계산')
        self.calc_btn.clicked.connect(self.on_calculate)
        self.clear_btn = QtWidgets.QPushButton('지우기')
        self.clear_btn.clicked.connect(self.on_clear)
        btn_layout.addWidget(self.calc_btn)
        btn_layout.addWidget(self.clear_btn)
        layout.addLayout(btn_layout)

        self.origin_label = QtWidgets.QLabel('출발지 확인: -')
        self.dest_label = QtWidgets.QLabel('도착지 확인: -')
        self.distance_label = QtWidgets.QLabel('총거리: -')
        layout.addWidget(self.origin_label)
        layout.addWidget(self.dest_label)
        layout.addWidget(self.distance_label)

        self.map_btn = QtWidgets.QPushButton('지도에서 보기')
        self.map_btn.setEnabled(False)
        self.map_btn.clicked.connect(self.open_map)
        layout.addWidget(self.map_btn, alignment=QtCore.Qt.AlignLeft)

        self.setLayout(layout)

        self.origin_coord = None
        self.dest_coord = None

    def geocode(self, query):
        url = 'https://nominatim.openstreetmap.org/search'
        headers = {'User-Agent': 'distance-app/1.0 (contact: example@example.com)'}
        params = {'q': query, 'format': 'json', 'limit': 1}
        try:
            resp = requests.get(url, headers=headers, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if not data:
                return None
            item = data[0]
            return {
                'display_name': item.get('display_name'),
                'lat': float(item.get('lat')),
                'lon': float(item.get('lon'))
            }
        except Exception:
            return None

    def on_calculate(self):
        origin_text = self.origin_edit.text().strip()
        dest_text = self.dest_edit.text().strip()
        if not origin_text or not dest_text:
            QtWidgets.QMessageBox.warning(self, '입력 필요', '출발지와 도착지 둘 다 입력해주세요.')
            return

        self.calc_btn.setEnabled(False)
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        try:
            o = self.geocode(origin_text)
            d = self.geocode(dest_text)
        finally:
            self.calc_btn.setEnabled(True)
            QtWidgets.QApplication.restoreOverrideCursor()

        if not o:
            QtWidgets.QMessageBox.warning(self, '조회 실패', f'출발지 조회 실패: "{origin_text}"')
            self.origin_label.setText('출발지 확인: -')
            self.origin_coord = None
        else:
            self.origin_label.setText('출발지 확인: ' + o['display_name'])
            self.origin_coord = (o['lat'], o['lon'])

        if not d:
            QtWidgets.QMessageBox.warning(self, '조회 실패', f'도착지 조회 실패: "{dest_text}"')
            self.dest_label.setText('도착지 확인: -')
            self.dest_coord = None
        else:
            self.dest_label.setText('도착지 확인: ' + d['display_name'])
            self.dest_coord = (d['lat'], d['lon'])

        if self.origin_coord and self.dest_coord:
            dist_km = haversine(self.origin_coord[0], self.origin_coord[1], self.dest_coord[0], self.dest_coord[1])
            self.distance_label.setText(f'총거리: {dist_km:.3f} km')
            self.map_btn.setEnabled(True)
        else:
            self.distance_label.setText('총거리: -')
            self.map_btn.setEnabled(False)

    def open_map(self):
        if not (self.origin_coord and self.dest_coord):
            return
        lat1, lon1 = self.origin_coord
        lat2, lon2 = self.dest_coord
        # Open OSM directions (attempt using osrm engine). If engine unsupported, OSM will try available one.
        url = f'https://www.openstreetmap.org/directions?engine=osrm_car&route={lat1},{lon1};{lat2},{lon2}'
        webbrowser.open_new_tab(url)

    def on_clear(self):
        self.origin_edit.clear()
        self.dest_edit.clear()
        self.origin_label.setText('출발지 확인: -')
        self.dest_label.setText('도착지 확인: -')
        self.distance_label.setText('총거리: -')
        self.origin_coord = None
        self.dest_coord = None
        self.map_btn.setEnabled(False)


def main():
    app = QtWidgets.QApplication(sys.argv)
    win = DistanceApp()
    win.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
