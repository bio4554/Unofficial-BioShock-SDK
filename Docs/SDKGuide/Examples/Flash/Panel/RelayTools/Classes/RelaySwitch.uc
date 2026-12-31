// Place in the player's path. Each accepted pulse triggers the configured event.
class RelaySwitch extends Actor implements IHandleMovieEvents
    placeable;

var() name PulseEvent;
var int Charges;
var int Revision;
var transient string Ticket;
var transient FlashMovie View;
var transient FlashPanelHost Host;
var transient Pawn UserPawn;
var transient bool Waiting;
var transient float Deadline;

function Refresh()
{
    // Change the ticket after every accepted pulse, even during the same visit.
    Revision++;
    Ticket = string(Name) $ "_" $ string(Revision);
    Waiting = true;
    Deadline = Level.TimeSeconds + 3.0;
    View.CallMethodStringInt("Refresh", Ticket, Charges);
}

function ClosePanel()
{
    if (Host == None)
        return;
    View = None;
    UserPawn = None;
    Ticket = "";
    Waiting = false;
    SetTimer(0, false);
    if (Level.GetFlashLiaison() != None)
        Level.GetFlashLiaison().UnRegisterForAllMovieEvents(self);
    Host.StopPanel();
    // Movie callbacks run while the player can still have queued work.
    SetTimer(0.25, false);
}

function OpenPanel(Pawn P)
{
    local FlashGUIController Gui;
    local FlashLiaison Bus;

    if (P == None || Level.GetLocalPlayerController() == None ||
        P != Level.GetLocalPlayerController().Pawn || Host != None)
        return;
    Gui = Level.GetFlashGUIController();
    Bus = Level.GetFlashLiaison();
    if (Gui == None || Bus == None)
        return;
    Host = new class'FlashPanelHost';
    UserPawn = P;
    Bus.RegisterForMovieEvent(self, 'FP_Sample_Relay_Ready');
    Bus.RegisterForMovieEvent(self, 'FP_Sample_Relay_Pulse');
    Bus.RegisterForMovieEvent(self, 'FP_Sample_Relay_Close');
    View = Host.Open(Gui, 'FP_Sample_Relay');
    if (View == None)
    {
        ClosePanel();
        return;
    }
    SetTimer(0.25, true);
    Refresh();
}

function bool HasControl()
{
    return View != None && UserPawn != None && Level.GetLocalPlayerController() != None &&
        Level.GetLocalPlayerController().Pawn == UserPawn &&
        Level.GetFlashGUIController() != None &&
        Level.GetFlashGUIController().GetTopPlayingMovie() == View;
}

function OnMovieEvent(name Event, MovieEventData Data)
{
    if (!HasControl() || Data == None || Data.GetValue('Ticket') != Ticket)
        return;
    if (Event == 'FP_Sample_Relay_Close')
        ClosePanel();
    else if (Event == 'FP_Sample_Relay_Ready')
        Waiting = false;
    else if (Event == 'FP_Sample_Relay_Pulse' && !Waiting && Charges > 0)
    {
        Charges--;
        Refresh();
        TriggerEvent(PulseEvent, self, UserPawn);
    }
}

event Timer()
{
    if (View == None && Host != None)
    {
        Host.Release();
        Host = None;
        return;
    }
    if (!HasControl() || (Waiting && Level.TimeSeconds >= Deadline))
        ClosePanel();
}

event Touch(Actor Other)
{
    OpenPanel(Pawn(Other));
}

event UnTouch(Actor Other)
{
    if (Other == UserPawn)
        ClosePanel();
}

event PostLoadGame()
{
    Super.PostLoadGame();
    SetTimer(0, false);
    ClosePanel();
}

event Destroyed()
{
    ClosePanel();
    Super.Destroyed();
}

defaultproperties
{
    Charges=3
    bHidden=True
    bCollideActors=True
    bBlockActors=False
    CollisionRadius=96
    CollisionHeight=80
}
