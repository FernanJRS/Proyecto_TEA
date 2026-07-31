#!/bin/bash

IP=$1

ssh -i /home/fernan/.ssh/mikrotik_tea_key admin@$1 "ip pool print"
