#!/bin/bash
IP=$1
USER=$2

while true
	do
		valor1=$(tail -n1  /home/$2/TEA/data/datosconexion.txt | cut -d " " -f6)
		valor2=$(tail -n1  /home/$2/TEA/data/datosconexion.txt | cut -d " " -f6)

		if [ $valor1 == "ttl=64" ];
			then
				# Confirmar que el TTL no sea un dato viejo
				if ping -c 1 -W 1 $IP > /dev/null 2>&1
				then
					echo $valor1
					echo "SI CONEXION"
					echo 1 > /home/$2/TEA/data/estado.txt
				else
					echo "NO CONEXION - TTL ANTIGUO"
					echo 0 > /home/$2/TEA/data/estado.txt
				fi
		elif [ $valor2 == "Unreachable" ];
			then
				echo $valor2
				echo "NO CONEXION"
				echo 0 > /home/$2/TEA/data/estado.txt
		else
			echo "NO SE DETECTÓ PALABRA CLAVE"
			echo 0 > /home/$2/TEA/data/estado.txt
		fi

		sleep 0.5
	done
