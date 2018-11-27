set heading off;

select 'Sessions on database '||substr(name,1,8) from v$database;

set heading on
set linesize 1000

select
       substr(a.spid,1,9) pid,
       b.seconds_in_wait  seconds_in_wait,
       substr(b.sid,1,5) sid,
       substr(b.serial#,1,5) ser#,
       substr(b.machine,1,6) box,
       substr(b.username,1,10) username,
       substr(b.status,1,10) status,
--       b.server,
       substr(b.osuser,1,8) os_user
from v$session b, v$process a
where
b.paddr = a.addr
and type='USER'
and b.username like 'LOCO_TL%'
order by spid;
