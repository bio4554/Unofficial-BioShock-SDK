// Place on a level floor with 67 units from the actor origin to the ground.
// The sentry pursues the player in a clear corridor. A head hit drains two charges.
class HarborSentry extends Actor implements IDamagee
    placeable
    dependson(HarborGauge);

#exec SKELETALMESH METADATA MESH=HarborWorks.HarborSentryRig.Body FILE=..\HarborWorks\Art\Patrol.txt
#exec SKELETALMESH NOTIFY MESH=HarborWorks.HarborSentryRig.Body CLIP=Patrol ID=ReleaseLeft TIME=0.05 CLASS=Engine.AnimNotify_FootIK FootIdx=0 FootIKEnabledState=kFootIK_Disable
#exec SKELETALMESH NOTIFY MESH=HarborWorks.HarborSentryRig.Body CLIP=Patrol ID=LandLeft TIME=0.45 CLASS=Engine.AnimNotify_FootIK FootIdx=0 FootIKEnabledState=kFootIK_Enable
#exec SKELETALMESH NOTIFY MESH=HarborWorks.HarborSentryRig.Body CLIP=Patrol ID=ReleaseRight TIME=0.55 CLASS=Engine.AnimNotify_FootIK FootIdx=1 FootIKEnabledState=kFootIK_Disable
#exec SKELETALMESH NOTIFY MESH=HarborWorks.HarborSentryRig.Body CLIP=Patrol ID=LandRight TIME=0.95 CLASS=Engine.AnimNotify_FootIK FootIdx=1 FootIKEnabledState=kFootIK_Enable
#exec SKELETALMESH NOTIFY MESH=HarborWorks.HarborSentryRig.Body CLIP=Strike ID=Impact TIME=0.5 CLASS=Engine.AnimNotify_PoseMarker PoseName=StrikePeak

var(Harbor) int Charge;
var(Harbor) float AlertDistance, Reach, DamagePerStrike;
var HarborGauge Gauge;
var transient Ragdoll PhysicsRig;
var transient AimPoseTargetTracker Sight;
var name Action;
var float StandAt, StrikeAt, ReadyAt;
var Vector StandPosition;
var Rotator StandFacing;

event int GetDesiredAnimationCapabilities()
{
    return Super.GetDesiredAnimationCapabilities() | kDAC_AnimationLocomotion
        | kDAC_AimPoseTargetTracker | kDAC_HeadTargetTracker | kDAC_FootIKTracker | kDAC_Ragdoll;
}

function ChangeAction(name Next)
{
    if (Action == Next)
        return;
    Action = Next;
    PlayAnimationOnChannelFlatEaseIn(0, Next, 0.12, kCAIF_EndBehaviorLoop);
}

event PostBeginPlay()
{
    Super.PostBeginPlay();
    ChangeAction('Idle');
    ForcePoseUpdate();
    Gauge = Spawn(class'HarborGauge', self);
    if (Gauge != None)
        AttachToBone(Gauge, 'Watch');
    RefreshTrackers();
    SetTimer(0.1, true);
}

event PostLoadGame()
{
    Super.PostLoadGame();
    RefreshTrackers();
}

function RefreshTrackers()
{
    Sight = GetAimPoseTargetTracker();
    if (Sight != None)
        Sight.ApplyAimPoseSetup('Sight');
    PhysicsRig = GetRagdoll();
    if (PhysicsRig != None)
        PhysicsRig.SetRisePoseMatchingEnabled(false);
}

function KnockDown(int Cost)
{
    if (Charge <= 0)
        return;
    if (StandAt <= 0)
    {
        StandPosition = Location;
        StandFacing = Rotation;
    }
    Charge -= Cost;
    StrikeAt = 0;
    SetPhysics(PHYS_None);
    ChangeAction('Idle');
    if (Sight != None)
        Sight.UntrackTarget();
    StandAt = Level.TimeSeconds + 3;
    if (PhysicsRig != None)
    {
        PhysicsRig.SetMotorsEnabled(false, 0);
        PhysicsRig.Fall(false);
        HavokActivate(true);
        HavokSetLinearVelocityAll(vect(0,15,-110));
    }
    if (Charge <= 0)
        SetTimer(0, false);
}

function TakeDamage(DamageStimuliSet DamageStimuli, float CritChance, Actor Damager,
    Vector HitLocation, Vector HitNormal, Vector HitImpulseDirection, name EffectEventName,
    float DamageAttenuation, name HitHighBone, name HitLowBone, bool WasMeleeAttack)
{
    if (HitHighBone == 'Head' || HitLowBone == 'Head')
        KnockDown(2);
    else
        KnockDown(1);
}

function TakeScriptedDamage(DamageStimuliSet.DamageStimulusType DamageType, float DamageAmount,
    float DamageChance, optional Actor Damager)
{
    if (DamageAmount > 0 && FRand() < DamageChance)
        KnockDown(1);
}

event Timer()
{
    local PlayerController Player;
    local ShockPawn Victim;
    local Vector Delta;
    local float Distance;
    local Rotator Facing;

    if (StandAt > 0)
    {
        if (Level.TimeSeconds < StandAt)
            return;
        StandAt = 0;
        if (PhysicsRig != None)
        {
            PhysicsRig.SetMotorsEnabled(true, 0.5);
            PhysicsRig.Rise(true);
            // The fallen pose leaves the actor origin at the pelvis on the floor.
            SetLocation(StandPosition);
            SetRotation(StandFacing);
        }
        ReadyAt = Level.TimeSeconds + 1;
        return;
    }
    Player = Level.GetLocalPlayerController();
    if (Player != None)
        Victim = ShockPawn(Player.Pawn);
    if (Victim != None)
    {
        Delta = Victim.Location - Location;
        Distance = VSize(Delta);
        if (Distance > AlertDistance || !FastTrace(Victim.Location, Location))
            Victim = None;
    }
    if (StrikeAt > 0 && Level.TimeSeconds >= StrikeAt)
    {
        StrikeAt = 0;
        if (Victim != None && Distance <= Reach)
            Victim.TakeSimpleDamage(STIMULUS_Scripted, DamagePerStrike, 1, self);
    }
    if (Level.TimeSeconds < ReadyAt)
        return;
    if (Victim == None)
    {
        if (Sight != None)
            Sight.UntrackTarget();
        SetPhysics(PHYS_None);
        ChangeAction('Idle');
        return;
    }
    Facing = Rotator(Delta);
    Facing.Pitch = 0;
    SetRotation(Facing);
    if (Sight != None && Sight.GetTrackedTarget() != Victim)
        Sight.TrackTarget(Victim);
    if (Distance > Reach)
    {
        SetPhysics(PHYS_RootMotion);
        ChangeAction('Patrol');
    }
    else
    {
        SetPhysics(PHYS_None);
        Action = 'Strike';
        PlayAnimationOnChannelFlatEaseIn(0, Action, 0.12, kCAIF_EndBehaviorPause);
        StrikeAt = Level.TimeSeconds + 0.5;
        ReadyAt = Level.TimeSeconds + 1.3;
    }
}

event Destroyed()
{
    if (Gauge != None)
        Gauge.Destroy();
    Super.Destroyed();
}

defaultproperties
{
    Mesh=SkeletalMesh'HarborWorks.HarborSentryRig.Body'
    DrawType=DT_Mesh
    bGameRelevant=True
    bInGameRenderable=True
    bCollideActors=True
    bBlockActors=True
    bProjTarget=True
    bCollideWorld=True
    bUnlit=True
    CollisionRadius=24
    CollisionHeight=66
    ShouldSerializeSkeletonInstance=True
    Charge=4
    AlertDistance=640
    Reach=78
    DamagePerStrike=4
}
