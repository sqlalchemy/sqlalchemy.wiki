## ReleaseSteps

Assume version X.Y.Z

1. website prep 
    1. cd to sqlalchemyorg tree
    1. create site/_posts/NNN. sqla X.Y.Z released.rst; git add
    1. edit sqlalchemyorg/site/download.html.mako, update all X.Y.Z/X_Y_Z
    1. links to CHANGES should be updated as CHANGES_X_Y_Z; an apache rule does the redirect to the docs
    1. edit site/_templates/sidebar_widgets/release.mako, update all X.Y.Z/X_Y_Z, update release date,
         update "What's New?" to point to `/blog/YYYY/MM/DD/sqlalchemy-X.Y.Z-released/`, i.e. the
         slug from the blog post
    1. blogodev
    1. test at http://localhost:8080 - check download.html, sidebar on all pages, 
         CHANGES, "What's New?" links, blog posts
    1. git commit -a
1. startup
    1. git clone -b rel_X_Y from dev/sqlalchemy to tmp/saXYZ
    1. cd tmp/saXYZ
1. version number
    1. version number in `lib/sqlalchemy/__init__.py` -> `__version__`
    1. version number in `doc/build/conf.py` -> `release`
    1. release date in `doc/build/conf.py` -> `release_date`
    1. version number in doc/build/changelog/changelog_XX.rst
    1. release date in doc/build/changelog/changelog_XX.rst
1. check new major version (these should be totally done long before a release)
    1. major version in: docs/build/intro.rst, docs/build/core/tutorial.rst, docs/build/orm/tutorial.rst
    1. ensure correct "upgrading from P to Q" in docs/build/intro.rst
1. new year / other (should be done long before a release)
    1. Current year in copyright message in all files
    1. Current year in LICENSE
    1. Ensure AUTHORS up to date
1. tagged tree prep
    1. git commit -a
    1. edit setup.cfg, remove `tag_build=dev`
    1. cd doc/build; make dist-html
1. test source build
    1. cd tmp/saXYZ
    1. python setup.py sdist
    1. cd ..; tar -zxf saXYZ/dist/SQLAlchemy-X.Y.Z.tar.gz
    1. Browse docs at tmp/SQLAlchemy-X.Y.Z/doc/index.html
    1. python setup.py test - make sure the full blown setuptools test works
1. create tag
    1. cd tmp/saXYZ
    1. git tag rel_X_Y_Z
1. Beta release - upload to bitbucket files
1. prod release - send to pypi
    1. cd tmp/saXYZ
    1. python setup.py register
    1. python setup.py sdist upload
1. prepare tag/changelog for push
    1. cd /path/to/master
    1. git checkout rel_X_Y
    1. git pull tmp/saXYZ
    1. git fetch --tags tmp/saXYZ
    1. git checkout master
    1. git show rel_X_Y doc/build/changelog/changelog_XX.rst | patch -p1
    1. git commit -a
    1. git mergeto <other forwards revs>
    1. git push --all
    1. git push --tags
1. update site
    1. cd into sqlalchemyorg tree; git push ln2; git push
    1. check sqlalchemy.org
    1. check docs.sqlalchemy.org, readthedocs should have the new version
1. update docs
    1. go to readthedocs/sqlalchemy, do a doc build for rel_0_X
1. Roadmap
    1. Ensure a milestone for the next version, i.e. X.Y.Z+1, is present.
    1. Navigate to the X.Y.Z milestone - close it.   Move all remaining 
         tickets to the X.Y.Z+1 milestone.
1. additional announcements
    1. email to sqlalchemy@googlegroups.com; sqlalchemy-devel@googlegroups.com; 
         "SQLAlchemy X.Y.Z Released".   Comments, paste CHANGES for that release only at 
         bottom of email, include download link
