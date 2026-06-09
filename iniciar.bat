@echo off
chcp 65001 >nul
title Painel do Corretor
cd /d "%~dp0"

echo ============================================
echo    PAINEL DO CORRETOR - iniciando...
echo ============================================
echo.

REM Verifica se o Python esta instalado
py --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado.
    echo Instale o Python em https://www.python.org/downloads/
    echo IMPORTANTE: marque a opcao "Add Python to PATH" durante a instalacao.
    echo.
    pause
    exit /b
)

echo Instalando/atualizando dependencias (so demora na primeira vez)...
py -m pip install --quiet --upgrade pip
py -m pip install --quiet -r requirements.txt

echo.
echo Abrindo o painel no seu navegador...
echo (Para FECHAR o painel depois, feche esta janela preta.)
echo.
py -m streamlit run app.py

pause
