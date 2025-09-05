#!/bin/bash

# Set variables
APP_NAME="WeekndPresale"
APP_DIR="$APP_NAME.app"
CONTENTS_DIR="$APP_DIR/Contents"
MACOS_DIR="$CONTENTS_DIR/MacOS"
RESOURCES_DIR="$CONTENTS_DIR/Resources"

# Remove previous app if it exists
if [ -d "$APP_DIR" ]; then
    echo "Removing existing application bundle..."
    rm -rf "$APP_DIR"
fi

# Create directory structure
echo "Creating application bundle structure..."
mkdir -p "$MACOS_DIR"
mkdir -p "$RESOURCES_DIR"

# Create Info.plist
echo "Creating Info.plist..."
cat > "$CONTENTS_DIR/Info.plist" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>WeekndPresale</string>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
    <key>CFBundleIdentifier</key>
    <string>com.weeknd.presale</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>WeekndPresale</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0</string>
    <key>CFBundleVersion</key>
    <string>1</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
EOF

# Create launcher script
echo "Creating launcher script..."
cat > "$MACOS_DIR/WeekndPresale" << 'EOF'
#!/bin/bash

# Get the directory where the script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
RESOURCES_DIR="$DIR/../Resources"
cd "$RESOURCES_DIR"

# Run the app with Terminal
open -a Terminal "$RESOURCES_DIR/run-app.sh"
EOF

# Make launcher executable
chmod +x "$MACOS_DIR/WeekndPresale"

# Create run script in Resources
echo "Creating app runner script..."
cat > "$RESOURCES_DIR/run-app.sh" << 'EOF'
#!/bin/bash

# Get the directory where the script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

# Activate virtual environment and run the app
source venv/bin/activate
python presale.py

# Keep terminal open after completion
echo "Press any key to close this window..."
read -n 1
EOF

# Make run script executable
chmod +x "$RESOURCES_DIR/run-app.sh"

# Copy necessary files to Resources
echo "Copying application files..."
# Create a simplified venv with only required packages
mkdir -p "$RESOURCES_DIR/venv/bin"
mkdir -p "$RESOURCES_DIR/venv/lib/python3.9/site-packages"

# Copy just the Python files instead of entire venv
cp presale.py "$RESOURCES_DIR/"
cp emails.txt "$RESOURCES_DIR/"

# Create a simple script to install dependencies when first run
cat > "$RESOURCES_DIR/setup_deps.sh" << 'EOF'
#!/bin/bash
# Create a new virtual environment
python3 -m venv venv
source venv/bin/activate
pip install rich requests importlib-metadata
EOF
chmod +x "$RESOURCES_DIR/setup_deps.sh"

# Modify run-app.sh to check for and install dependencies
cat > "$RESOURCES_DIR/run-app.sh" << 'EOF'
#!/bin/bash

# Get the directory where the script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

# Check if venv exists, if not run setup
if [ ! -d "venv/lib/python3.9/site-packages/rich" ]; then
    echo "First run - setting up dependencies..."
    ./setup_deps.sh
fi

# Activate virtual environment and run the app
source venv/bin/activate
python presale.py

# Keep terminal open after completion
echo "Press any key to close this window..."
read -n 1
EOF
chmod +x "$RESOURCES_DIR/run-app.sh"

# Create a simple app icon placeholder
echo "Creating icon placeholder..."
touch "$RESOURCES_DIR/AppIcon.icns"

echo "Application bundle created: $APP_DIR"
echo "You can now double-click on $APP_DIR to run the application"
echo "Note: On first run, the app will automatically install required dependencies."
