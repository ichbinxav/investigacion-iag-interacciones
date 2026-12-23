# espera FICHERO: termina cuando existe
until [ -e "$1" ]; do sleep 10; done; echo listo $1
