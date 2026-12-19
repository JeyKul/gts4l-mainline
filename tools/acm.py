import os,sys,time,termios,tty
fd=os.open('/dev/ttyACM0',os.O_RDWR|os.O_NOCTTY); tty.setraw(fd)
cmd=sys.argv[1]; t=float(sys.argv[2]) if len(sys.argv)>2 else 3
os.write(fd,(cmd+'; echo __END__\n').encode())
out=b'';end=time.time()+t
import select
while time.time()<end:
    r,_,_=select.select([fd],[],[],0.3)
    if r:
        out+=os.read(fd,65536)
        if b'__END__\r\n' in out.split(b'echo __END__',1)[-1] or out.rstrip().endswith(b'__END__'): break
sys.stdout.write(out.decode(errors='replace'))
