# Orbit Law Test

A small desktop program that asks one question: what does it take for data to tell an inverse-square force (p = 2) from a slightly different one (p = 2.02)?

It simulates a 2D orbit, adds random noise to the positions and fits both laws by least squares. The main window reports how long a record must be before p = 2 is clearly preferred. The explorer window shows how orbit shape (eccentricity), noise and sampling change the answer, with and without unknown starting conditions and pull strength.

## Download

- [Download Orbit_Law_Test.exe](https://github.com/polarvapourer/Object-Law-Test/releases/download/v1.1.0/Orbit_Law_Test.exe)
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
python -m PyInstaller --onefile --windowed --name Orbit_Law_Test --icon assets/orbit.ico --add-data "assets/orbit.ico;assets" app.py
```

The program appears at `dist\Orbit_Law_Test.exe`. It is not code-signed.

## Limits

- One planet around a fixed star, in two dimensions.
- The same integration method makes the data and fits it, which flatters the fit.
- The noise level is assumed known, and only p = 2 and p = 2.02 are compared.
- The explorer uses one average orbit size, eccentricity up to 0.6, and reports the middle score of a few trials.
- Masses of several bodies are not fitted, and no images are involved.
- It is a toy inspired by a paper, not a reproduction of it.

## Reference

Chen, Y., Xu, Z., Liu, Y.-X. and Li, J. (2026). Digital tycho: Benchmarking scientific discovery by AI through active telescope observations. arXiv. Available at: https://arxiv.org/abs/2612.40894v1 

## License

MIT. See the [LICENSE](https://github.com/polarvapourer/Object-Law-Test/blob/main/LICENSE).