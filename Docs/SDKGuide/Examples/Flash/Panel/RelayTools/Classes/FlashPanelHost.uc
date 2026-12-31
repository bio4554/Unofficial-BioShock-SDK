// One owner per open panel. Keep this object transient, then call StopPanel and Release on exit.
// Use the registered movie when BSSE reloads the controller at startup.
// Otherwise borrow an idle SmallFile slot and restore it after playback.
class FlashPanelHost extends Object;

var private FlashGUIController Gui;
var private FlashMovie Slot;
var private FlashMovie Saved;
var private string ActiveFile;

private function CopySettings(FlashMovie Target, FlashMovie Source)
{
    Target.Filename = Source.Filename;
    Target.PCFilename = Source.PCFilename;
    Target.BackgroundMovie = Source.BackgroundMovie;
    Target.BackgroundMovie_43 = Source.BackgroundMovie_43;
    Target.InputContextName = Source.InputContextName;
    Target.bShowMouseCursor = Source.bShowMouseCursor;
    Target.Inputs = Source.Inputs;
}

function StopPanel()
{
    if (Slot != None && Gui != None && Slot.Filename == ActiveFile &&
        Gui.GetPlayingMovie(Slot.Name) == Slot)
        Gui.StopMovie(Slot.Name);
}

// Call after the stop has drained, outside the movie callback.
function Release()
{
    if (Slot == None)
        return;
    if (Gui != None && Slot.Filename == ActiveFile)
    {
        if (Gui.GetPlayingMovie(Slot.Name) != None)
            return;
        Gui.UnloadMovie(Slot.Name);
        if (Saved != None)
            CopySettings(Slot, Saved);
    }
    Slot = None;
    Saved = None;
    Gui = None;
}

function FlashMovie Open(FlashGUIController Controller, name PanelName)
{
    local FlashMovie Candidate, Settings, Controls;
    local int i;

    if (Controller == None || Slot != None || !(Left(string(PanelName), 3) ~= "FP_"))
        return None;
    ActiveFile = "..\\FlashMovies\\" $ string(PanelName) $ ".swf";
    Settings = FlashMovie(DynamicFindObject("Transient." $ string(PanelName), class'FlashMovie'));
    for (i = 0; i < Controller.MovieName.Length; i++)
    {
        if (Controller.MovieName[i] == PanelName)
        {
            if (Settings == None || !(Settings.PCFilename ~= ActiveFile) ||
                Controller.GetPlayingMovie(PanelName) != None)
                return None;
            Gui = Controller;
            Slot = Settings;
            ActiveFile = Slot.Filename;
            return StartPanel();
        }
    }

    if (Controller.GetPlayingMovie('SmallFile') != None)
        return None;
    Candidate = FlashMovie(DynamicFindObject("Transient.SmallFile", class'FlashMovie'));
    Controls = FlashMovie(DynamicFindObject("Transient.ComboLock", class'FlashMovie'));
    if (Candidate == None || Controls == None ||
        !(Candidate.Filename ~= "..\\FlashMovies\\InfoBoxContainer.swf"))
        return None;

    if (Settings == None)
        Settings = new(, string(PanelName)) class'FlashMovie';
    Gui = Controller;
    Slot = Candidate;
    Saved = new class'FlashMovie';
    CopySettings(Saved, Slot);
    Gui.UnloadMovie(Slot.Name);
    Slot.PCFilename = ActiveFile;
    Slot.Filename = ActiveFile;
    if (Settings != None && Settings.PCFilename ~= ActiveFile &&
        Settings.Filename ~= ("..\\FlashMovies\\" $ string(PanelName) $ "-Pad.swf"))
        Slot.Filename = Settings.Filename;
    ActiveFile = Slot.Filename;
    Slot.InputContextName = 'WeaponStationUIActive';
    Slot.BackgroundMovie = "";
    Slot.BackgroundMovie_43 = "";
    Slot.bShowMouseCursor = true;
    Slot.Inputs = Controls.Inputs;
    return StartPanel();
}

private function FlashMovie StartPanel()
{
    if (!Gui.LoadMovie(Slot.Name) || Gui.PlayMovie(Slot.Name) != Slot ||
        Gui.GetPlayingMovie(Slot.Name) != Slot)
    {
        StopPanel();
        return None;
    }
    return Slot;
}
