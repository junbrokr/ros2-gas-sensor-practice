# ROS 2 가스 센서 실습

ROS 2 Humble로 만든 가스 센서 데이터 파이프라인이다. 가짜 센서가 값을 publish하면 다른 노드들이 그 값을 받아 경고를 내고 CSV로 저장한다. ROS 2의 기본 개념(node, topic, message, parameter, launch)을 직접 구현해 보려고 만들었다.

```
sensor_node ──(/gas/reading)──> analyzer_node    기준치를 넘으면 경고
                            └─> csv_logger_node  CSV 파일에 기록
```

센서는 실제 장치가 아니다. `sensor_node`가 난수로 값을 만든다.

## 환경

| 항목 | 버전 |
|---|---|
| OS | Windows 11 + WSL2 |
| 리눅스 | Ubuntu 22.04 |
| ROS | ROS 2 Humble |
| Python | 3.10 |

## 폴더 구조

```
ros2_ws/
├── README.md
├── .gitignore
└── src/
    ├── gas_interfaces/              메시지 정의 패키지 (ament_cmake)
    │   ├── msg/GasReading.msg
    │   ├── CMakeLists.txt
    │   └── package.xml
    └── gas_sensor_py/               노드 패키지 (ament_python)
        ├── gas_sensor_py/
        │   ├── sensor_node.py       센서 값을 만들어 publish
        │   ├── analyzer_node.py     값을 받아 기준치와 비교
        │   └── csv_logger_node.py   값을 받아 CSV에 저장
        ├── launch/gas_launch.py     세 노드를 한 번에 실행
        ├── setup.py                 실행 명령과 launch 파일 등록
        └── package.xml
```

## 패키지와 노드

### gas_interfaces

토픽으로 주고받는 메시지 `GasReading`을 정의한다.

```
string  gas_type        # 가스 종류. 예: "NH3"
float32 concentration   # 농도 (ppm)
float32 temperature     # 온도
float32 humidity        # 습도
```

### gas_sensor_py

| 노드 | 하는 일 | 토픽 |
|---|---|---|
| `sensor_node` | 1초마다 난수로 `GasReading`을 만들어 보낸다 | publish `/gas/reading` |
| `analyzer_node` | 농도가 `threshold` 이상이면 경고, 아니면 일반 로그를 찍는다 | subscribe `/gas/reading` |
| `csv_logger_node` | 받은 값을 시간과 함께 CSV 한 줄로 저장한다 | subscribe `/gas/reading` |

파라미터는 두 가지다.

| 노드 | 파라미터 | 기본값 | 설명 |
|---|---|---|---|
| `analyzer_node` | `threshold` | 70.0 | 경고 기준 농도. launch 파일에서는 50.0으로 지정한다 |
| `csv_logger_node` | `path` | `~/ros2_ws/logs/gas_log.csv` | CSV 저장 경로 |

## 설치와 빌드

ROS 2 Humble이 설치된 Ubuntu 22.04가 필요하다.

```bash
git clone <이 저장소 주소> ~/ros2_ws
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build
source install/setup.bash
```

터미널을 새로 열 때마다 `source install/setup.bash`를 다시 실행해야 한다.

## 실행

### launch로 한 번에

```bash
ros2 launch gas_sensor_py gas_launch.py
```

센서, 분석, 로깅 노드가 함께 뜬다. 종료는 `Ctrl+C` 한 번이다.

### 노드를 따로

```bash
ros2 run gas_sensor_py sensor_node
ros2 run gas_sensor_py analyzer_node
ros2 run gas_sensor_py csv_logger_node
```

### 파라미터 바꾸기

```bash
# 시작할 때 지정
ros2 run gas_sensor_py analyzer_node --ros-args -p threshold:=30.0

# 실행 중에 변경
ros2 param set /gas_analyzer_node threshold 30.0
```

## 데이터 확인

```bash
ros2 topic list
ros2 topic echo /gas/reading
ros2 topic hz /gas/reading
```

### CSV 로그

```bash
cat ~/ros2_ws/logs/gas_log.csv
```

```
time,gas_type,concentration,temperature,humidity
2026-12-19T13:43:56.820,NH3,29.91,25.52,50.73
```

### 그래프

```bash
ros2 run rqt_plot rqt_plot
```

위쪽 입력칸에 `/gas/reading/concentration`을 넣고 `+`를 누르면 농도 그래프가 그려진다.

### rosbag으로 기록하고 재생

```bash
mkdir -p ~/ros2_ws/bags && cd ~/ros2_ws/bags
ros2 bag record /gas/reading     # 기록 (Ctrl+C로 종료)
ros2 bag play <폴더이름>          # 센서 없이 재생
```

같은 이름의 폴더가 있으면 record가 실패한다. `-o` 옵션을 빼면 시간이 붙은 이름이 자동으로 정해진다.

## 자주 겪은 문제

| 증상 | 원인과 해결 |
|---|---|
| PowerShell에서 `ros2`를 못 찾는다 | ROS는 WSL 안에만 있다. `wsl`로 들어간 뒤 실행한다 |
| `executable not found` | `setup.py`의 `entry_points`에 노드를 등록했는지 확인한다 |
| `ros2 launch`가 파일을 못 찾는다 | `setup.py`의 `data_files`에 launch 폴더를 등록하고 다시 빌드한다 |
| 센서 값이 섞여서 들어온다 | `sensor_node`가 두 개 떠 있다. 먼저 띄운 노드를 끈다 |
| `colcon build` 권한 에러 | Windows 쪽에서 만든 폴더가 root 소유다. 파일은 WSL 터미널이나 VS Code WSL로 만든다 |
| `rqt_plot` 창이 너무 크다 | `QT_AUTO_SCREEN_SCALE_FACTOR=0 QT_SCALE_FACTOR=0.6`을 앞에 붙여 실행한다 |

## 앞으로 해 볼 것

- 실제 가스 센서 연결 (시리얼, USB)
- Service와 Action 예제
- 분석 로직 테스트 코드
