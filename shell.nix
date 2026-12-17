{pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {

    buildInputs =[
        pkgs.python3
        pkgs.python3Packages.pytest
        pkgs.python3Packages.pytest-mock
        pkgs.python3Packages.pycryptodome
    ];

    shellHook = ''
        echo ""
        echo ""
        echo "=================  FileVault dev environment  ================="
        echo ""
        echo "     Welcome to dev enviroment, FileVault is under the MIT     "
        echo "   license, so you can copy, modify, merge, distribute, etc.   "
        echo "     for more info about the license, read the LICENSE file     "
        echo ""
        echo ""
        echo " - Run tests with: pytest -v"
    '';
    
}
