class Player(Base):
    __tablename__ = 'player'
    id = Column(Integer, primary_key=True)
    #extra columns here...

class Alliance(Base):
    __tablename__ = 'alliance'
    id = Column(Integer, primary_key=True)
    #extra columns here...

class Intel(Base):
    __tablename__ = 'intel'
    player_id = Column(Integer, ForeignKey(Player.id), primary_key=True, autoincrement=False)
    alliance_id = Column(Integer, ForeignKey(Alliance.id), index=True)
    #extra columns here...

# Association object pattern relations
Player.intel = relation(Intel, uselist=False, backref="player")
Intel.alliance = relation(Alliance)

# Using as a secondary/intermediary table
Player.alliance = relation(Alliance, Intel.__table__, uselist=False, backref="players")

# with an instance of player, to set it's alliance:
if player.intel is None:
    player.intel = Intel()
player.intel.alliance = alliance

# it'd be nice to be able to just do:
player.alliance = alliance
# this works fine if player.intel has not been created yet, but if it has it fails
# we can try checking player.alliance, but player.alliance is None if either intel has not been created or intel.alliance is unset

# two possible routes, I've no idea which is easier/better:
# assigning to the secondary relation (player.alliance) can check and update instead of always inserting
# OR, some way to differentiate the relation (player.alliance is None) if player.intel doesn't exist, or because intel.alliance is unset

# as said in post, this would just be a syntax nicety, using the association object pattern, and using the secondary relation as a viewonly would suffice