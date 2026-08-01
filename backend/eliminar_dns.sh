#!/bin/bash
ssh -T -o LogLevel=Error -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 'ip dns set servers="" allow-remote-requests=no'
