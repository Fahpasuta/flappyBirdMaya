# -*- coding: utf-8 -*-
from __future__ import print_function
import sys
import random
from PySide2 import QtWidgets

try:
    import maya.cmds as cmds
    import maya.OpenMayaUI as omui
    import shiboken2 as shiboken
    IN_MAYA = True
except Exception:
    IN_MAYA = False


def get_maya_main_window():
    if not IN_MAYA:
        return None
    ptr = omui.MQtUtil.mainWindow()
    if ptr is None:
        return None
    return shiboken.wrapInstance(int(ptr), QtWidgets.QWidget)


class FlappyGame(object):
    def __init__(self):
        self.bird = None
        self.pipeTop = None
        self.pipeBottom = None
        self.background = None
        self.pipeTopY = 11
        self.pipeBottomY = -5
        self.ground = None
        self.birdY = 5.0
        self.velocity = 0.0
        self.pipeX = 10.0
        self.gravity = 0.1
        self.score = 0
        self.running = False
        self.paused = False

    def setup_scene(self):
        if not IN_MAYA:
            return
        all_transforms = cmds.ls(type='transform')
        if all_transforms:
            cmds.delete(all_transforms)

        self.background = cmds.polyPlane(w=40, h=20, n='background')[0]
        cmds.rotate(90, 0, 0, self.background)
        cmds.move(0, 5, -2, self.background)
        sky_shader = cmds.shadingNode('lambert', asShader=True, name='skyShader')
        sky_sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name='skyShaderSG')
        cmds.connectAttr(sky_shader + '.outColor', sky_sg + '.surfaceShader', force=True)
        cmds.setAttr(sky_shader + '.color', 0.53, 0.81, 0.92, type='double3')
        cmds.select(self.background)
        cmds.hyperShade(assign=sky_shader)

        self.ground = cmds.polyCube(w=40, h=4, n='ground')[0]
        cmds.move(0, -7, 0, self.ground)
        ground_shader = cmds.shadingNode('lambert', asShader=True, name='groundShader')
        ground_sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name='groundShaderSG')
        cmds.connectAttr(ground_shader + '.outColor', ground_sg + '.surfaceShader', force=True)
        cmds.setAttr(ground_shader + '.color', 0, 0.5, 0, type='double3')
        cmds.select(self.ground)
        cmds.hyperShade(assign=ground_shader)

        self.bird = cmds.polySphere(r=0.5, n='bird')[0]
        cmds.move(0, self.birdY, 0, self.bird)
        bird_shader = cmds.shadingNode('lambert', asShader=True, name='birdShader')
        bird_sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name='birdShaderSG')
        cmds.connectAttr(bird_shader + '.outColor', bird_sg + '.surfaceShader', force=True)
        cmds.setAttr(bird_shader + '.color', 1, 1, 0, type='double3')
        cmds.select(self.bird)
        cmds.hyperShade(assign=bird_shader)

        self.pipeTop = cmds.polyCube(w=1, h=12, d=1, n='pipeTop')[0]
        self.pipeBottom = cmds.polyCube(w=1, h=12, d=1, n='pipeBottom')[0]
        pipe_shader = cmds.shadingNode('lambert', asShader=True, name='pipeShader')
        pipe_sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name='pipeShaderSG')
        cmds.connectAttr(pipe_shader + '.outColor', pipe_sg + '.surfaceShader', force=True)
        cmds.setAttr(pipe_shader + '.color', 0, 0.6, 0, type='double3')
        cmds.select([self.pipeTop, self.pipeBottom])
        cmds.hyperShade(assign=pipe_shader)

        self.reset_pipes()

        self.birdY = 5.0
        self.velocity = 0.0
        self.pipeX = 10.0
        self.score = 0
        self.running = False
        self.paused = False

    def reset_pipes(self):
        top_height = random.uniform(6, 12)
        bottom_height = random.uniform(6, 12)
        center = random.uniform(2, 8)
        gap_size = random.uniform(3, 6)

        self.pipeTopY = center + gap_size / 2 + top_height / 2
        self.pipeBottomY = center - gap_size / 2 - bottom_height / 2

        cmds.scale(1, top_height / 12.0, 1, self.pipeTop)
        cmds.scale(1, bottom_height / 12.0, 1, self.pipeBottom)

        cmds.move(self.pipeX, self.pipeTopY, 0, self.pipeTop, a=True)
        cmds.move(self.pipeX, self.pipeBottomY, 0, self.pipeBottom, a=True)

    def flap(self):
        self.velocity = 1.2

    def update(self):
        if not self.running or self.paused:
            return False

        self.velocity -= self.gravity
        self.birdY += self.velocity
        cmds.move(0, self.birdY, 0, self.bird, a=True)

        self.pipeX -= 0.3
        cmds.move(self.pipeX, self.pipeTopY, 0, self.pipeTop, a=True)
        cmds.move(self.pipeX, self.pipeBottomY, 0, self.pipeBottom, a=True)

        if self.pipeX < -10:
            self.pipeX = 10
            self.reset_pipes()
            self.score += 1

        if self.birdY < 0:
            self.running = False

        if -1 < self.pipeX < 1:
            margin = 0.5
            top_scale = cmds.getAttr(self.pipeTop + ".scaleY") * 12.0
            bottom_scale = cmds.getAttr(self.pipeBottom + ".scaleY") * 12.0
            top_half = top_scale / 2.0
            bottom_half = bottom_scale / 2.0
            top_min = self.pipeTopY - top_half
            bottom_max = self.pipeBottomY + bottom_half
            if (self.birdY + margin > top_min) or (self.birdY - margin < bottom_max):
                self.running = False
        return self.running
