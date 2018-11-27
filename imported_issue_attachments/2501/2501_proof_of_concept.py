from sqlalchemy.orm import unitofwork

class MagicProp(object):
    def __init__(self, mapper):
        self.mapper = self.parent = mapper
        mapper._dependency_processors.append(self)

    def per_property_preprocessors(self, uow):
        # in the flush, this is called first.

        mapper = ChildEntity.__mapper__

        saves = unitofwork.SaveUpdateAll(uow, mapper)
        deletes = unitofwork.DeleteAll(uow, mapper)

        # here, we'd figure out, or maybe just unconditionally set,
        # that hey, we have some things that need to be deleted before
        # we do the saves.   so we say, hey do the DeleteAll
        # before the SaveUpdateAll.  The UOW has already said the opposite,
        # so by doing this it will hit a cycle, and break up the "All"
        # into a bunch of per-state commands.
        uow.dependencies.add((deletes, saves))

        # here, we put ourselves in as a preprocessor so that we continue
        # to be included in things.  "False" is "fromparent" which I would
        # have to remember what that means.
        uow.register_preprocessor(self, False)


    def per_property_flush_actions(self, uow):
        # this is called next in the flush.  Here, we establish
        # ourself as a "dependency" on the unit of work being able to
        # SaveUpdateAll for our mapper - we need to run first.

        saves = unitofwork.SaveUpdateAll(
                                        uow,
                                        self.mapper)

        # tell the UOW that we need to run for all the states
        # during the flush.
        # run for the "saves" (not the deletes?) and again
        # fromparent=False.
        before_save = unitofwork.ProcessAll(uow, self, False, False)
        uow.dependencies.update([
            (before_save, saves)
        ])

        # this part is a hack b.c. we aren't part of a MapperProperty.
        # so we add into this extra dictionary here, "hey yes when you
        # figure out which states we apply to, we apply to all of them
        # for this mapper".  The uow should have some better instruction
        # here, a new flag when we create the ProcessAll() above.
        uow._mapper_for_dep[(self.mapper, self)] = True


    def per_state_flush_actions(self, uow, states, isdelete):
        # finally, we get called when the UOW has decided, "OK,
        # we need to figure out on a state-by-state basis which of you
        # does what when".  So here we figure out all of our states
        # that need to be deleted first.

        saves = unitofwork.SaveUpdateAll(
                                        uow,
                                        self.mapper)
        deletes = unitofwork.DeleteAll(uow, self.mapper)

        # for the moment, we're doing an across-the-board
        # "do all deletes before saves".  ideally this would take into
        # account specifics, like primary keys (meaning the row switch
        # idea goes away? [ticket:1277]) and unique constraint cols.

        if isdelete:
            for state in states:
                del_ = unitofwork.DeleteState(uow, state, self.mapper)

                # say yes, delete this state before all the saves!
                uow.dependencies.add((del_, saves))

                # here, this should really be a "discard()" - the UOW
                # currently has a state-level "do saves before deletes!"
                # rule as well, specifically to support "row switch".
                # or if we do away with row switch then we don't need this.
                # (see comment in SaveUpdateAll.per_state_flush_actions)
                uow.dependencies.remove((saves, del_))
        else:
            for state in states:
                sav = unitofwork.SaveUpdateState(uow, state, self.mapper)

                # same thing, get rid of the "protect the row switch"
                # logic (see comment in DeleteAll.per_state_flush_actions)
                uow.dependencies.remove((sav, deletes))

    def presort_deletes(self, uowcommit, states):
        pass

    def presort_saves(self, uow, states):
        pass

    def prop_has_changes(self, uow, states, isdelete):
        return True

    def process_deletes(self, uowcommit, states):
        pass

    def process_saves(self, uowcommit, states):
        pass

if __name__ == '__main__':
    from sqlalchemy import create_engine
    from sqlalchemy import Column, Integer, String, Float, UniqueConstraint, ForeignKey
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import sessionmaker, relationship, backref
    from sqlalchemy.orm.dependency import OneToManyDP, attributes

    Base = declarative_base()

    class ParentEntity(Base):
        __tablename__ = 'parent'

        id = Column(Integer, primary_key=True)
        name = Column(String)

    class ChildEntity(Base):
        __tablename__ = 'child'

        __table_args__ = (UniqueConstraint('parent_id', 'z', name='child_uk'),)

        id = Column(Integer, primary_key=True)
        parent_id = Column(Integer, ForeignKey('parent.id'), nullable=False)
        z = Column(Float)

        parent = relationship("ParentEntity",
                              backref=backref("children",
                                              cascade="all, delete-orphan"))

    engine = create_engine('sqlite://', echo=True)
    Session = sessionmaker(bind=engine)

    MagicProp(ChildEntity.__mapper__)

    sess = Session()
    Base.metadata.create_all(engine)

    p = ParentEntity(name='Datum')
    p.children = [ChildEntity(z=2.5), ChildEntity(z=3.5), ChildEntity(z=5.5)]
    sess.add(p)
    sess.commit()

    # Remove all existing children and create new, one of which is identical to a previously existing child
    p.children = [ChildEntity(z=4.0), ChildEntity(z=5.5)]
    sess.commit()