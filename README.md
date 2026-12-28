# Orbit Law Test

A small desktop program that asks one question: how long must you watch a planet before the data can tell an inverse-square force (p = 2) from a slightly different one (p = 2.02)?

It simulates a 2D orbit, adds random noise to the positions, fits both laws by least squares and reports the record length from which p = 2 is clearly preferred in every trial.

## Download

- [Download Orbit_Law_Test.exe](https://github.com/polarvapourer/Object-Law-Test/releases/download/v1.0.0/Orbit_Law_Test.exe)
- [View the latest release](https://github.com/polarvapourer/Object-Law-Test/releases/latest)

## Setup

Requires Python 3.15 on Windows.

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install numpy==2.5.5 scipy==1.18.1
python app.py
```

No accounts, keys or network access are needed.

## Test

```
python -m unittest
```

## Build a Windows .exe

```
python -m pip install pyinstaller==6.22.3
python -m unittest
python -m PyInstaller --onefile --windowed --name OrbitLawTest --icon assets/orbit.ico --add-data "assets/orbit.ico;assets" app.py
```

The program appears at `dist\OrbitLawTest.exe`. Ready-made builds are on the Releases page of this repository.

## Limits

- One planet around a fixed star, in two dimensions.
- The same integration method makes the data and fits it, which flatters the fit.
- The noise level is assumed known, and only p = 2 and p = 2.02 are compared.
- Masses of several bodies are not fitted, and no images are involved.
- It is a toy inspired by a paper, not a reproduction of it.

## Reference

Chen, Y., Xu, Z., Liu, Y.-X. and Li, J. (2026). Digital Tycho: benchmarking scientific discovery by AI through active telescope observations. arXiv:2612.40894 (preprint, not peer reviewed). https://arxiv.org/abs/2612.40894

## License

MIT. See the [LICENSE](https://github.com/polarvapourer/Object-Law-Test/blob/main/LICENSE).