'''
Here's the breakdown:

    * There is a M:M relationship between Artist and Song
    * There is a M:M relationship between Artist and Album
    * There is a M:M relationship between Album and Song
    * artists can be created independently of either Album or Song
    * Already-created artists can be added to Album.artists or 
        Song.artists during Album or Song creation

Below are sections that indicate the database setup; table and 
association setup; table creation; mappings; data; and finally, data 
insertion.

I have placed the following line where the exception is raised:
        # Note -- this is where it breaks:
'''
########################################################################
# Database
########################################################################
from sqlalchemy import create_engine

engine = create_engine('sqlite', {'filename':':memory:'})

########################################################################
# Tables and M:M Associations
########################################################################
from sqlalchemy import Table, Column
from sqlalchemy import ForeignKey
from sqlalchemy import Integer, String

artistTable = Table("artist", engine,
    Column("artist_id", Integer,primary_key=True),
    Column("artist_name", String(200)),
)

albumTable = Table("album", engine,
    Column("album_id", Integer, primary_key=True),
    Column("album_title", String(400), index=True),
)

albumArtistAssoc = Table("album_artists", engine,
    Column("album_id", Integer, ForeignKey("album.album_id")),
    Column("artist_id", Integer, ForeignKey("artist.artist_id")),
)

songTable = Table("song", engine,
    Column("song_id", Integer, primary_key=True),
    Column("album_id", Integer, ForeignKey("album.album_id")),
    Column("song_title", String(200)),
)

songArtistAssoc = Table("song_artists", engine,
    Column("song_id", Integer, ForeignKey("song.song_id")),
    Column("artist_id", Integer, ForeignKey("artist.artist_id")),
)

########################################################################
# Table Creation
########################################################################
artistTable.create()
albumTable.create()
albumArtistAssoc.create()
songTable.create()
songArtistAssoc.create()

########################################################################
# Mappings 
########################################################################
from sqlalchemy import mapper, relation

class Artist(object):
    artist_name = None
Artist.mapper = mapper(Artist, artistTable)

class Song(object):
    pass
Song.mapper = mapper(Song, songTable, properties = {
        'artists': relation(mapper(Artist, artistTable),
            songArtistAssoc, lazy=False)
    })

class Album(object):
    pass
Album.mapper = mapper(Album, albumTable, properties = {
        'artists': relation(mapper(Artist, artistTable),
            albumArtistAssoc, lazy=False),
        'tracks': relation(mapper(Song, songTable)),
    })

########################################################################
# Data 
########################################################################
data = [
    { 'artists': ['Bach', 'Performer1'],
    'title': 'Complete Organ Works',
    'discs': [
        {
            'tracks': ['Track 1', 'Track 2'],
        },
        {
            'tracks': ['Track 1', 'Track 2'],

        },
    ]},
    { 'artists': ['Bach', 'Performer2'],
    'title': 'Complete Lute Works',
    'discs': [
        {
            'tracks': ['Track 1', 'Track 2'],
        },
        {
            'tracks': ['Track 1', 'Track 2'],

        },
    ]},
]

########################################################################
# Data Insertion
########################################################################
from sqlalchemy import objectstore

for index, record in enumerate(data):
    print "Processing record '%i'..." % (index + 1)
    artistsToAdd = []
    # Process the album artists; under certain circumstances, some 
    # artists that exist in the data record will not be associated with 
    # songs whereas all the artists will always be associated with the 
    # albums.
    #
    # In this simple example, we are always adding to both albums and 
    # songs.
    for artist in record['artists']:
        haveArtist = Artist.mapper.select_by(
            artist_name=artist)
        if haveArtist:
            print "Artist '%s' already in database; not adding" % artist
            artistRow = haveArtist[0]
        else:
            print "Artist '%s' not in database; adding..." % artist
            artistRow = Artist()
            artistRow.artist_name = artist
        artistsToAdd.append(artistRow)
        objectstore.commit()

    print "Here are the artist rows that will be associated with"
    print "albums and songs:"
    print artistsToAdd

    # Process the album discs: multi-disc sets we treat as album
    # collections.
    for disc in record['discs']:
        album = Album()
        album.album_title = record['title']
        # Note -- this is where it breaks:
        album.artists.extend(artistsToAdd)
        for track in disc['tracks']:
            track = Song()
            # Note -- I haven't seen the error that pops up here;
            # it works just fine in PostgreSQL... ? There seems to be a 
            # problem inserting the album id into the song table... I'm
            # messing up somewhere, but I just can't see it :-(
            track.song_title = track
            # Note -- I would assume a similar problem would occur here?
            track.artists.extend(artistsToAdd)
            album.tracks.append(track)
        objectstore.commit()

    # Separate records visually
    print
    print
