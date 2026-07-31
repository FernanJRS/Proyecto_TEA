#!/bin/bash
ssh  -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.121 'ip dns set servers="" allow-remote-requests=no'
