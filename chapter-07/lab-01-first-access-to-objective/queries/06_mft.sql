SELECT regexp_extract(path, '[^\\]+$') AS file,
       strftime(si_created, '%Y-%m-%d %H:%M') AS si_created,
       strftime(si_modified, '%Y-%m-%d %H:%M') AS si_modified,
       strftime(fn_created, '%Y-%m-%d %H:%M') AS fn_created
FROM mft WHERE si_modified < si_created ;
