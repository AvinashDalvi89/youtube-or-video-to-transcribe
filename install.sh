#!/bin/bash
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration - UPDATE THIS WITH YOUR REPO URL
REPO_URL="https://github.com/AvinashDalvi89/youtube-or-video-to-transcribe.git"
INSTALL_DIR="$HOME/youtube-or-video-to-transcribe"

print_banner() {
    echo -e "${BLUE}"
    echo "╔═══════════════════════════════════════════╗"
    echo "║     YouTube to Transcribe Installer       ║"
    echo "╚═══════════════════════════════════════════╝"
    echo -e "${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${BLUE}→ $1${NC}"
}

# Detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS="linux"
        if command -v apt-get &> /dev/null; then
            PKG_MANAGER="apt"
        elif command -v dnf &> /dev/null; then
            PKG_MANAGER="dnf"
        elif command -v yum &> /dev/null; then
            PKG_MANAGER="yum"
        elif command -v pacman &> /dev/null; then
            PKG_MANAGER="pacman"
        else
            PKG_MANAGER="unknown"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
        PKG_MANAGER="brew"
    else
        print_error "Unsupported operating system: $OSTYPE"
        exit 1
    fi
    print_info "Detected OS: $OS"
}

# Check if command exists
command_exists() {
    command -v "$1" &> /dev/null
}

# Install FFmpeg
install_ffmpeg() {
    print_info "Installing FFmpeg..."

    case $PKG_MANAGER in
        apt)
            sudo apt-get update
            sudo apt-get install -y ffmpeg
            ;;
        dnf)
            sudo dnf install -y ffmpeg
            ;;
        yum)
            sudo yum install -y ffmpeg
            ;;
        pacman)
            sudo pacman -S --noconfirm ffmpeg
            ;;
        brew)
            brew install ffmpeg
            ;;
        *)
            print_error "Could not install FFmpeg automatically."
            print_warning "Please install FFmpeg manually: https://ffmpeg.org/download.html"
            exit 1
            ;;
    esac

    print_success "FFmpeg installed successfully"
}

# Check prerequisites
check_prerequisites() {
    echo ""
    print_info "Checking prerequisites..."

    # Check Python
    if command_exists python3; then
        PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
        print_success "Python 3 found: $PYTHON_VERSION"
    else
        print_error "Python 3 is required but not installed."
        print_warning "Please install Python 3.8+ from https://python.org"
        exit 1
    fi

    # Check pip
    if command_exists pip3 || command_exists pip; then
        print_success "pip found"
    else
        print_error "pip is required but not installed."
        exit 1
    fi

    # Check git
    if command_exists git; then
        print_success "git found"
    else
        print_error "git is required but not installed."
        exit 1
    fi

    # Check FFmpeg
    if command_exists ffmpeg; then
        FFMPEG_VERSION=$(ffmpeg -version 2>&1 | head -n1 | awk '{print $3}')
        print_success "FFmpeg found: $FFMPEG_VERSION"
    else
        print_warning "FFmpeg not found"
        echo ""
        read -p "Would you like to install FFmpeg? [Y/n] " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]] || [[ -z $REPLY ]]; then
            install_ffmpeg
        else
            print_warning "FFmpeg is required for audio extraction."
            print_warning "You can install it later or use Docker instead."
        fi
    fi
}

# Check for Docker (optional)
check_docker() {
    if command_exists docker; then
        print_success "Docker found (optional)"
        DOCKER_AVAILABLE=true
    else
        print_info "Docker not found (optional - for containerized usage)"
        DOCKER_AVAILABLE=false
    fi
}

# Clone or update repository
setup_repository() {
    echo ""

    if [ -d "$INSTALL_DIR" ]; then
        print_info "Existing installation found at $INSTALL_DIR"
        read -p "Would you like to update it? [Y/n] " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]] || [[ -z $REPLY ]]; then
            print_info "Updating repository..."
            cd "$INSTALL_DIR"
            git pull origin main || git pull origin master
            print_success "Repository updated"
        fi
    else
        print_info "Cloning repository to $INSTALL_DIR..."
        git clone "$REPO_URL" "$INSTALL_DIR"
        print_success "Repository cloned"
    fi

    cd "$INSTALL_DIR"
}

# Setup Python virtual environment
setup_virtualenv() {
    echo ""
    print_info "Setting up Python virtual environment..."

    cd "$INSTALL_DIR"

    if [ -d "venv" ]; then
        print_info "Virtual environment already exists"
    else
        python3 -m venv venv
        print_success "Virtual environment created"
    fi

    # Activate and install dependencies
    source venv/bin/activate

    print_info "Installing Python dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt

    print_success "Dependencies installed"
}

# Create shell aliases
create_aliases() {
    echo ""
    read -p "Would you like to create a 'transcribe' command alias? [Y/n] " -n 1 -r
    echo ""

    if [[ $REPLY =~ ^[Yy]$ ]] || [[ -z $REPLY ]]; then
        SHELL_RC=""
        if [ -f "$HOME/.zshrc" ]; then
            SHELL_RC="$HOME/.zshrc"
        elif [ -f "$HOME/.bashrc" ]; then
            SHELL_RC="$HOME/.bashrc"
        fi

        if [ -n "$SHELL_RC" ]; then
            ALIAS_CMD="alias transcribe='$INSTALL_DIR/venv/bin/python $INSTALL_DIR/cli.py'"

            if grep -q "alias transcribe=" "$SHELL_RC" 2>/dev/null; then
                print_info "Alias already exists in $SHELL_RC"
            else
                echo "" >> "$SHELL_RC"
                echo "# YouTube to Transcribe" >> "$SHELL_RC"
                echo "$ALIAS_CMD" >> "$SHELL_RC"
                print_success "Alias added to $SHELL_RC"
                print_warning "Run 'source $SHELL_RC' or restart your terminal to use it"
            fi
        else
            print_warning "Could not detect shell configuration file"
            print_info "Add this alias manually:"
            echo "  alias transcribe='$INSTALL_DIR/venv/bin/python $INSTALL_DIR/cli.py'"
        fi
    fi
}

# Print completion message
print_completion() {
    echo ""
    echo -e "${GREEN}╔═══════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║     Installation Complete!                ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════╝${NC}"
    echo ""
    echo "Installation directory: $INSTALL_DIR"
    echo ""
    echo -e "${BLUE}Usage:${NC}"
    echo ""
    echo "  # Activate virtual environment first"
    echo "  cd $INSTALL_DIR"
    echo "  source venv/bin/activate"
    echo ""
    echo "  # CLI usage"
    echo "  python cli.py \"https://youtube.com/watch?v=VIDEO_ID\""
    echo "  python cli.py video.mp4 --language mr --timestamps"
    echo ""
    echo "  # Web interface"
    echo "  python web/app.py"
    echo "  # Then open http://localhost:5000"
    echo ""

    if [ "$DOCKER_AVAILABLE" = true ]; then
        echo -e "${BLUE}Docker usage:${NC}"
        echo ""
        echo "  cd $INSTALL_DIR"
        echo "  docker build -t youtube-transcriber ."
        echo "  docker run --rm -p 5000:5000 youtube-transcriber web"
        echo ""
    fi

    echo -e "${BLUE}Documentation:${NC} $INSTALL_DIR/README.md"
    echo ""
}

# Main installation flow
main() {
    print_banner
    detect_os
    check_prerequisites
    check_docker
    setup_repository
    setup_virtualenv
    create_aliases
    print_completion
}

# Run main
main
