#!/bin/sh
# usage: ./build.sh SITE_URL VENUES_URL   (needs ../nsdeploy)
set -e
SITE_URL=$1 VENUES_URL=$2 PYTHONPATH=${NSDEPLOY:-../nsdeploy} ${PY:-python} make.py
rm -rf docs venues-site agents/sites
mv dist/referee docs && mv dist/venues venues-site && rmdir dist
touch docs/.nojekyll
printf '/*\n  Access-Control-Allow-Origin: *\n' > venues-site/_headers
