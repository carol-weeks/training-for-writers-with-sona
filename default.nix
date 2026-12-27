# nix-build: builds Training for Writers with Sona for Linux from TrainingForWritersWithSona-Linux.tar.gz
# in this folder if it is here, otherwise from the GitHub release.
{ pkgs ? import <nixpkgs> {} }:
let local = ./TrainingForWritersWithSona-Linux.tar.gz;
in pkgs.callPackage ./sona/package.nix {
  bundle = if builtins.pathExists local then local else null;
}
