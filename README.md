# Angle Archer Game

A physics-based archery game where you control the angle and power to hit targets. Features both classic gameplay and realistic air resistance physics!

## 🏹 Game Versions

### 1. Classic Version (`angle_archer_game.py`)
- Simple projectile physics
- Manual angle and power control
- Multiple targets to hit
- Score tracking system

### 2. Air Resistance Version (`angle_archer_game_with_air_resistance.py`)
- **Realistic physics** with air resistance
- **Drag force calculation**: F_drag = 0.5 * ρ * Cd * A * v²
- More challenging and realistic gameplay
- Educational physics demonstration

## 🎯 Features

- **Interactive Controls**: Adjust angle and power with arrow keys
- **Multiple Targets**: Random target generation
- **Projectile Trails**: Visual arrow paths
- **Physics Simulation**: Gravity and air resistance
- **Score System**: Points for hitting targets
- **Real-time Feedback**: See your shots in action

## 🎮 Controls

- **↑/↓ Arrow Keys** - Adjust shooting angle
- **←/→ Arrow Keys** - Adjust power
- **Spacebar** - Shoot arrow
- **R** - Reset targets and score
- **Q** - Quit game

## 🚀 How to Run

### Prerequisites
- Python 3.x
- pygame

### Installation
```bash
pip install pygame
```

### Run the Games
```bash
# Classic version
python angle_archer_game.py

# Air resistance version
python angle_archer_game_with_air_resistance.py
```

## 🧮 Physics

### Classic Version
- Simple parabolic trajectory
- Gravity: 0.2 (game units)
- No air resistance

### Air Resistance Version
- **Air Density**: 1.225 kg/m³
- **Drag Coefficient**: 0.47 (sphere approximation)
- **Arrow Mass**: 20 grams
- **Realistic drag force** opposing motion
- **Speed-dependent resistance**

## 🎓 Educational Value

This game teaches:
- **Projectile Motion**: Understanding parabolic paths
- **Physics Concepts**: Gravity, velocity, acceleration
- **Air Resistance**: How drag affects projectiles
- **Ballistics**: Real-world shooting physics
- **Problem Solving**: Adjusting aim for different targets

## 🎯 Gameplay Tips

### Classic Version:
- Higher angles for distant targets
- More power for farther shots
- Practice makes perfect!

### Air Resistance Version:
- Arrows travel shorter distances
- Need more power for same range
- Higher angles often work better
- Wind resistance slows arrows over time

## 🔧 Technical Features

- **60 FPS** smooth gameplay
- **Real-time physics** calculations
- **Visual feedback** with arrow trails
- **Responsive controls** for precise aiming
- **Scalable difficulty** with random targets

## 🏆 Game Modes

- **Target Practice**: Hit randomly placed targets
- **Score Challenge**: Maximize your points
- **Physics Learning**: Compare versions to understand air resistance

## 📝 License

MIT License - Perfect for educational use and modifications!

## 🤝 Contributing

Great project for learning:
- Game physics programming
- Pygame development
- Mathematical modeling
- Educational game design
