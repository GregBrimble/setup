#import <Foundation/Foundation.h>
#import <AppKit/AppKit.h>
#import <CoreGraphics/CoreGraphics.h>
#import <dispatch/dispatch.h>
#include <math.h>
#include <stdlib.h>

static NSBackgroundActivityScheduler *activity;
static NSArray<NSString *> *displayCommand;
static NSSet<NSNumber *> *lastDisplays;
static NSSet<NSNumber *> *observedDisplays;
static NSUInteger displayGeneration;
static BOOL displayConnectionChanged;
static dispatch_queue_t displayQueue;
static id screenObserver;
static int runCommand(NSArray<NSString *> *command) {
    @autoreleasepool {
        NSTask *task = [NSTask new];
        task.executableURL = [NSURL fileURLWithPath:command[0]];
        task.arguments = [command subarrayWithRange:NSMakeRange(1, command.count - 1)];
        NSError *error = nil;
        if (![task launchAndReturnError:&error]) {
            NSLog(@"Could not start background command: %@", error);
            return 1;
        }
        [task waitUntilExit];
        if (task.terminationStatus != 0)
            NSLog(@"Background command exited with status %d", task.terminationStatus);
        return task.terminationStatus;
    }
}

static NSSet<NSNumber *> *connectedDisplays(void) {
    uint32_t count = 0;
    if (CGGetOnlineDisplayList(0, NULL, &count) != kCGErrorSuccess || count == 0) return nil;
    NSMutableData *storage = [NSMutableData dataWithLength:count * sizeof(CGDirectDisplayID)];
    CGDirectDisplayID *ids = storage.mutableBytes;
    if (CGGetOnlineDisplayList(count, ids, &count) != kCGErrorSuccess) return nil;
    NSMutableSet<NSNumber *> *connected = [NSMutableSet set];
    for (uint32_t i = 0; i < count; i++) [connected addObject:@(ids[i])];
    return [connected copy];
}

static void scheduleDisplayProfile(void) {
    NSUInteger generation = ++displayGeneration;
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 3 * NSEC_PER_SEC), dispatch_get_main_queue(), ^{
        if (generation != displayGeneration) return;
        NSSet<NSNumber *> *connected = connectedDisplays();
        if (!connected) {
            NSLog(@"Displays: could not enumerate connected displays.");
            return;
        }
        BOOL connectionChanged = displayConnectionChanged;
        displayConnectionChanged = NO;
        if (!connectionChanged && [lastDisplays isEqualToSet:connected]) {
            NSLog(@"Displays: display set unchanged; leaving manual settings alone.");
            return;
        }
        lastDisplays = [connected copy];
        NSLog(@"Displays: checking saved profiles for %lu connected display(s).", (unsigned long)connected.count);
        dispatch_async(displayQueue, ^{
            int status = runCommand(displayCommand);
            if (status != 0) {
                dispatch_async(dispatch_get_main_queue(), ^{ lastDisplays = nil; });
            }
        });
    });
}

static void displayChanged(CGDirectDisplayID display, CGDisplayChangeSummaryFlags flags, void *context) {
    if (flags & kCGDisplayBeginConfigurationFlag) return;
    dispatch_async(dispatch_get_main_queue(), ^{
        NSLog(@"Displays: received change for display %u (flags 0x%x).", display, flags);
        if (flags & (kCGDisplayAddFlag | kCGDisplayRemoveFlag)) displayConnectionChanged = YES;
        scheduleDisplayProfile();
    });
}

int main(void) {
    @autoreleasepool {
        NSArray<NSString *> *args = NSProcessInfo.processInfo.arguments;
        if (args.count == 2 && [args[1] isEqualToString:@"--help"]) {
            puts("gregd ACTIVITY_ID INTERVAL_SECONDS COMMAND [ARG...]\n"
                 "gregd --display-command SCRIPT ACTIVITY_ID INTERVAL_SECONDS COMMAND [ARG...]\n"
                 "gregd --once COMMAND [ARG...]");
            return 0;
        }
        if (args.count >= 3 && [args[1] isEqualToString:@"--display-command"]) {
            if (![args[2] isAbsolutePath]) return 64;
            displayCommand = @[@"/usr/bin/python3", @"-u", args[2], @"auto"];
            NSMutableArray *remaining = [args mutableCopy];
            [remaining removeObjectsInRange:NSMakeRange(1, 2)];
            args = remaining;
        }
        BOOL once = args.count >= 2 && [args[1] isEqualToString:@"--once"];
        NSUInteger commandIndex = once ? 2 : 3;
        if (args.count <= commandIndex || ![args[commandIndex] isAbsolutePath]) {
            NSLog(@"Provide an absolute command path; use --help for usage.");
            return 64;
        }
        NSArray<NSString *> *command = [args subarrayWithRange:NSMakeRange(commandIndex, args.count - commandIndex)];
        if (once) return runCommand(command);

        double interval = 0;
        NSScanner *scanner = [NSScanner scannerWithString:args[2]];
        if (args[1].length == 0 || ![scanner scanDouble:&interval] || !scanner.isAtEnd || !isfinite(interval) || interval <= 0) {
            NSLog(@"Provide an activity identifier and a positive interval in seconds.");
            return 64;
        }
        activity = [[NSBackgroundActivityScheduler alloc] initWithIdentifier:args[1]];
        activity.repeats = YES;
        activity.interval = interval;
        if (displayCommand) {
            [NSApplication sharedApplication];
            [NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
            displayQueue = dispatch_queue_create("com.gregbrimble.gregd.displays", DISPATCH_QUEUE_SERIAL);
            observedDisplays = connectedDisplays();
            screenObserver = [NSNotificationCenter.defaultCenter
                addObserverForName:NSApplicationDidChangeScreenParametersNotification
                object:nil queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification *notification) {
                    NSSet<NSNumber *> *connected = connectedDisplays();
                    if (connected && ![observedDisplays isEqualToSet:connected]) {
                        displayConnectionChanged = YES;
                        observedDisplays = connected;
                    }
                    NSLog(@"Displays: received AppKit screen-change notification (%lu online).", (unsigned long)connected.count);
                    scheduleDisplayProfile();
                }];
            CGError error = CGDisplayRegisterReconfigurationCallback(displayChanged, NULL);
            if (error != kCGErrorSuccess) {
                NSLog(@"Could not watch display connections: %d", error);
                return 1;
            }
            NSLog(@"Displays: watching connection changes; debounce 3 seconds.");
            scheduleDisplayProfile();
        }
        [activity scheduleWithBlock:^(NSBackgroundActivityCompletionHandler completion) {
            @autoreleasepool {
                if (activity.shouldDefer) {
                    completion(NSBackgroundActivityResultDeferred);
                    return;
                }
                runCommand(command);
                completion(NSBackgroundActivityResultFinished);
            }
        }];
        NSLog(@"Scheduled background activity with macOS: interval %.0f seconds, tolerance %.0f seconds", activity.interval, activity.tolerance);
        if (displayCommand) [NSApp run];
        else CFRunLoopRun();
    }
    return 0;
}
