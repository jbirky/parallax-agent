#!/bin/sh
# Copies the Beamer project, with its .bib and a matplotlib PDF figure, into the run's folder
cp -R "$(dirname "$0")/beamer-talk" .
