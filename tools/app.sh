#!/usr/bin/env bash
# Compila la app: tools/app.sh CODIGO NOMBRE  (hace falta ANDROID_HOME, y la llave en LLAVE con su clave en LLAVE_CLAVE)
set -euo pipefail
cd "$(dirname "$0")/.."; COD=$1; NOM=$2; FEED=${FEED:-https://raw.githubusercontent.com/EternalKronos/bankrupt/main/canal/}
BT=$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1); PL=$(ls -d "$ANDROID_HOME"/platforms/* | sort -V | tail -1)/android.jar; O=salida/app; rm -rf $O; mkdir -p $O/{gen,cls,assets,dex}
python3 tools/construir.py web; WEB=$(grep -oE '\bv: *[0-9]+' juego/version.js | grep -oE '[0-9]+'); cp -r salida/www $O/assets/www; cp tools/lib/marca.png $O/assets/
mkdir -p $O/gen/app/bankrupt; cat > $O/gen/app/bankrupt/Config.java <<J
package app.bankrupt; final class Config { static final int CODE = $COD, WEB = $WEB; static final String NAME = "$NOM", FEED = "$FEED"; }
J
$BT/aapt2 compile --dir android/res -o $O/res.zip
$BT/aapt2 link -o $O/base.apk -I $PL --manifest android/AndroidManifest.xml --min-sdk-version 26 --target-sdk-version 35 --version-code $COD --version-name "$NOM" --java $O/gen -A $O/assets -0 mp3 -0 woff2 -0 webp -0 jpg $O/res.zip
javac -nowarn -Xlint:-options -source 8 -target 8 -bootclasspath $PL:$BT/core-lambda-stubs.jar -d $O/cls $(find android/java $O/gen -name '*.java') 2>&1 | grep -vE '^(Picked|Note)' || true
$BT/d8 --release --min-api 26 --lib $PL --output $O/dex $(find $O/cls -name '*.class')
(cd $O/dex && zip -q ../base.apk classes.dex); $BT/zipalign -f -p 4 $O/base.apk $O/al.apk
$BT/apksigner sign --ks "$LLAVE" --ks-pass env:LLAVE_CLAVE --ks-key-alias bankrupt --out salida/BankRupt-$NOM.apk $O/al.apk; rm -f salida/*.idsig; ls -la salida/BankRupt-$NOM.apk
