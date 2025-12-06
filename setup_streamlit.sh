#!/bin/bash
# Setup script for Streamlit Cloud deployment

echo "Setting up Streamlit Cloud deployment..."

# Create .streamlit directory if it doesn't exist
mkdir -p .streamlit

# Create config file
cat > .streamlit/config.toml << EOF
[server]
headless = true
port = 8501
enableCORS = false
enableXsrfProtection = false

[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"
EOF

echo "✓ Streamlit configuration created"
echo "Ready for deployment to Streamlit Cloud!"

